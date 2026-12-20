/* global Sha1, luxon */
/** Caisse du restaurant AITE : le cœur, patch de PosStore (spécification,
 * partie 4.1).
 *
 * Tous les patchs commencent par `if (!this.aiteActif) return super…` : une
 * autre caisse de la même base n'est pas touchée.
 *
 * Incrément 2 — le code et le plan verrouillé :
 * - le plan est l'écran de repos, toujours verrouillé : tout retour au plan
 *   fait oublier l'employé (`showScreen("FloorScreen")`), sauf pendant
 *   « Déplacer ou réunir » ; plus d'écran « Déverrouiller la caisse » ni
 *   d'écran de veille ; retour au plan après 5 minutes sans toucher l'écran ;
 * - toucher une table depuis le plan demande toujours le code ;
 * - `showScreen` est le point de passage unique des écrans de commande, de
 *   paiement et de la liste des commandes (code, table d'un collègue,
 *   paiement réservé) ;
 * - les gestes réservés : ouvrir et fermer la caisse (code vérifié par le
 *   serveur), espèces, encaisser, imprimer le rapport.
 *
 * Incrément 3 — la table :
 * - une table libre demande le nombre de personnes, dans la même fenêtre que
 *   le code, après avoir relu l'état des tables sur le serveur ; l'addition
 *   est enregistrée aussitôt, sans produit, « ouverte par » la personne
 *   identifiée ;
 * - l'addition quittée (retour au plan, autre table, autre code, onglet,
 *   liste des commandes, numéro tapé, « + ») est enregistrée au nom de la
 *   personne qui l'a remplie, avant tout changement d'identité (T19) ; la
 *   caisse envoie au serveur la personne identifiée et le déplacement en
 *   cours (division, réunion), pour le journal des saisies ;
 * - « Déplacer ou réunir » : la table d'un collègue (R19), les personnes qui
 *   s'additionnent et l'heure la plus ancienne, une part portée sur une table
 *   libre (étape personnes) ;
 * - un numéro qui n'est pas sur le plan ouvre une table à ce nom (code,
 *   personnes) ; la vente sans table (« + ») suit la case de la caisse.
 *
 * Incrément 4 — annuler ce qui est parti :
 * - tout produit compte comme « à envoyer », même d'une famille sans
 *   imprimante (REST-10 critère 4) ;
 * - une seule fenêtre (`AiteAnnulationPopup`) pour annuler un produit
 *   envoyé, une table qui a des produits envoyés (« Annuler la table », la
 *   corbeille de « Commandes ») et les tables encore ouvertes à la
 *   fermeture : combien, le code d'un responsable vérifié par le serveur, le
 *   motif ; la personne identifiée ne change pas ; une clé de demande par
 *   annulation, gardée jusqu'à ce que la baisse soit appliquée (un nouvel
 *   essai après R27 la réutilise) ;
 * - l'addition absorbée par « Déplacer ou réunir » est signalée au serveur
 *   avant d'être annulée (`aite_marquer_fusion`) : ce n'est pas une
 *   annulation.
 *
 * Incrément 5 — le plan en couleurs ; les produits épuisés :
 * - `aiteTic()` (minuterie de 30 secondes du plan et de l'écran de commande)
 *   fait recalculer couleurs et durées ; `aiteAlerte(minutes)` applique le
 *   délai de la caisse ;
 * - un produit suivi en stock qui n'en a plus n'est pas ajouté (R11), au
 *   toucher d'une carte, à la lecture d'un code-barres, au retour de la
 *   fenêtre de configuration (la variante choisie) et à la hausse d'une
 *   quantité au pavé. Le disponible de tous les produits suivis est gardé en
 *   mémoire 60 secondes, lu en une requête (`aite_stock_disponible`), relu à
 *   l'ouverture de l'écran de commande ; le serveur est relu avant de
 *   décider si le reste connu est de 2 ou moins (T20) ou ne suffit pas : la
 *   caisse ne refuse qu'après une relecture qui a abouti. Hors connexion, ou
 *   si la relecture n'aboutit pas, on vend (Q59).
 *
 * Plusieurs groupes sur une même table (demande du Messager : « sur une
 * table, deux groupes qui consomment et peuvent avoir deux factures
 * séparées ») :
 * - le premier groupe est l'addition de la table (« 12 ») ; un autre groupe
 *   est une addition SANS table, nommée « 12B », « 12C », « 12D », qui garde
 *   sa table dans `aite_table_groupe_id`. Règle unique : « c'est un groupe si
 *   `aite_table_groupe_id` est rempli ET `table_id` est vide ». Jamais deux
 *   additions ouvertes sur la même table : Odoo les confondrait ;
 * - « Actions » → « Nouveau groupe à cette table » (`aiteNouveauGroupe`) :
 *   aucune question, l'écran de commande vide du groupe ; il n'existe sur le
 *   serveur qu'à son premier envoi (« J'envoie », ou l'écran quitté avec un
 *   produit saisi) ;
 * - toucher une table qui a deux groupes ou plus : après le code, la fenêtre
 *   « Table 12 — quel groupe ? » (`aiteChoisirGroupe`) ; une table à un seul
 *   groupe se comporte comme avant ;
 * - la table reste occupée tant qu'un groupe est ouvert ; le ticket d'un
 *   groupe porte « Table 12B ».
 *
 * Une salle qui ne demande pas le nombre de personnes (case « Demander le
 * nombre de personnes » du plan de salle décochée ; demande du Messager du
 * 19/12/2026 pour sa salle « À emporter ») : `aiteDemandePersonnes(table)`
 * est faux pour ses tables. Aucune étape « personnes » n'y est ouverte — ni
 * dans la fenêtre du code depuis le plan, ni depuis l'écran de commande
 * (sélecteur « Table », numéro tapé qui tombe sur une de ses tables), ni pour
 * une part portée sur une de ses tables libres) ; l'addition est ouverte à
 * `PERSONNES_SANS_QUESTION`. Le bouton du nombre de personnes n'y apparaît
 * que pour corriger une addition venue d'une autre salle (« Déplacer ou
 * réunir ») ou ouverte avant la mise à niveau avec plus d'une personne, et
 * l'en-tête du ticket d'Odoo n'imprime pas « Invités ». Le code, les droits,
 * le verrou, la relecture de l'état des tables et l'addition enregistrée
 * aussitôt ne changent pas.
 *
 * Une couleur par envoi (demande du Messager du 19/12/2026 ; réglage de la
 * caisse `aite_couleur_par_envoi`, décoché d'office ; utils/couleurs.js) :
 * le serveur numérote chaque envoi parti d'une table (`aite_numero_envoi`) ;
 * le plan donne à une table occupée la couleur de son plus grand numéro
 * (`aiteNumeroEnvoiDeLaTable`). « Déplacer ou réunir » : l'addition d'arrivée
 * garde le plus grand des deux numéros ; une part divisée reçoit celui de
 * l'addition divisée (le serveur ne l'accepte que pendant le déplacement).
 *
 * Garder l'employé identifié (demande du Messager du 19/12/2026 : « entrer
 * le code à chaque fois est un peu lourd » ; utils/identification.js) :
 * réglage de la caisse `aite_delai_identification`, en minutes. À 0
 * (d'office), tout ce qui précède est inchangé. À N > 0 :
 * - le retour au plan finit la VISITE (l'addition quittée est enregistrée au
 *   nom de qui l'a remplie, le code tapé est oublié) mais garde l'employé :
 *   son nom et le cadenas « Verrouiller » sont sur le plan, et toucher une
 *   table, « Commandes » ou un numéro ne redemande pas le code ;
 * - un seul délai d'inactivité, celui du réglage : après N minutes sans
 *   toucher l'écran, retour au plan VERROUILLÉ (il remplace les 5 minutes ;
 *   le paiement commencé n'est toujours pas interrompu) ;
 * - une identification gardée (`aiteGardee` : pas de code tapé depuis le
 *   retour au plan) ne permet aucun geste de responsable (chef de salle et
 *   au-dessus : annuler ce qui est parti, espèces, fermer la caisse,
 *   rembourser, ardoise, prix, Backend) : `aitePeut` répond non et le code
 *   est redemandé (`aiteConfirmerResponsable`) ; les droits d'un serveur
 *   restent ceux d'un serveur ;
 * - le cadenas, le rechargement de la page, les N minutes et l'ouverture de
 *   la caisse verrouillent ; toucher le nom permet à un autre de prendre la
 *   main ; chaque tablette garde sa propre identification (en mémoire).
 */
import { patch } from "@web/core/utils/patch";
import { PosStore } from "@point_of_sale/app/store/pos_store";
import { makeAwaitable } from "@point_of_sale/app/store/make_awaitable_dialog";
import { ConnectionLostError, RPCError } from "@web/core/network/rpc";
import { deserializeDateTime, serializeDateTime } from "@web/core/l10n/dates";
import { uuidv4 } from "@point_of_sale/utils";
import { getOrderChanges } from "@point_of_sale/app/models/utils/order_change";
// Fixe l'ordre des patchs : ceux de pos_hr et du restaurant d'abord.
import "@pos_hr/overrides/models/pos_store";
import "@pos_restaurant/overrides/models/pos_store";
import { AiteCodePopup } from "@aite_pos_restaurant/components/code_popup/code_popup";
import { AiteAnnulationPopup } from "@aite_pos_restaurant/components/annulation_popup/annulation_popup";
import { AiteGroupesPopup } from "@aite_pos_restaurant/components/groupes_popup/groupes_popup";
import { AiteRapportFermeturePopup } from "@aite_pos_restaurant/components/rapport_fermeture_popup/rapport_fermeture_popup";
import { GROUPES_MAXIMUM, nomDuGroupeSuivant } from "@aite_pos_restaurant/utils/groupes";
import { MESSAGES, TEXTES, TITRES } from "@aite_pos_restaurant/utils/messages";
import {
    dateDEnvoi,
    partEnvoyee,
    porteDuNonEnvoye,
    quantiteEnvoyee,
} from "@aite_pos_restaurant/utils/envoi";
import { alerte } from "@aite_pos_restaurant/utils/alerte";
import { numeroDeLaTable } from "@aite_pos_restaurant/utils/couleurs";
import { demanderPleinEcran, estUnTelephone } from "@aite_pos_restaurant/utils/ecran";
import {
    PERSONNES_SANS_QUESTION,
    boutonPersonnesVisible,
    etapeDeLaTable,
    personnesDuTicket,
    salleDemandePersonnes,
} from "@aite_pos_restaurant/utils/personnes";
import {
    codeAuToucher,
    delaiInactivite,
    gesteDeResponsable,
    minutesGardees,
} from "@aite_pos_restaurant/utils/identification";

/** Écrans qui demandent quelqu'un d'identifié (point de passage `showScreen`). */
const ECRANS_A_CODE = ["ProductScreen", "PaymentScreen", "TicketScreen"];

/** Le disponible des produits suivis est gardé en mémoire 60 secondes (T20). */
const MEMOIRE_STOCK = 60000;
/** À 2 ou moins de reste connu, le serveur est réinterrogé avant d'ajouter. */
const SEUIL_STOCK = 2;
/** Un ajout n'attend pas le précédent plus de 10 secondes. */
const ATTENTE_AJOUT = 10000;

patch(PosStore.prototype, {
    /** Vrai si la case « Service à table contrôlé » est cochée sur une caisse
     * de restaurant qui se connecte avec les employés (pos.config est chargé
     * avec tous ses champs). */
    get aiteActif() {
        const config = this.config;
        return Boolean(
            config?.aite_mode_restaurant && config.module_pos_restaurant && config.module_pos_hr
        );
    },

    // ------------------------------------------------------------------
    // Le plan sur la tablette ; le plein écran (18.0.1.0.19)
    // ------------------------------------------------------------------

    /** Odoo choisit plan ou liste une fois, au chargement, d'après la
     * largeur de la fenêtre (liste sous 992 pixels) ou le choix gardé par le
     * navigateur (`floorPlanStyle`). En mode, le choix suit l'écran de
     * l'appareil (`aiteChoisirStylePlan`) et la caisse demande le plein
     * écran au premier toucher. */
    async afterProcessServerData() {
        const resultat = await super.afterProcessServerData(...arguments);
        if (this.aiteActif) {
            this.aiteChoisirStylePlan();
            this.aitePleinEcranAuToucher();
        }
        return resultat;
    },

    /** La liste des tables sur un téléphone, le plan dessiné partout
     * ailleurs (le plan se met à l'échelle de la place : FloorScreen). Le
     * choix gardé par le navigateur est ignoré : sur la tablette du Messager,
     * un « floorPlanStyle » resté à « kanban » la bloquait en liste, et le
     * bouton qui le change est masqué en mode. Rappelé quand la taille de la
     * fenêtre change et au retour sur le plan. */
    aiteChoisirStylePlan() {
        if (!this.aiteActif || this.isEditMode) {
            return;
        }
        const style = estUnTelephone() ? "kanban" : "default";
        if (this.floorPlanStyle !== style) {
            this.floorPlanStyle = style;
        }
    },

    /** Plein écran au premier toucher : les barres d'Android et de Chrome
     * prennent 170 points sur les 600 de la tablette en paysage. Chrome
     * n'accepte la demande que juste après un geste de l'utilisateur (un
     * toucher lui donne ce droit pour quelques secondes).
     * - Seul un doigt compte : un `touchend` marque le toucher, et le clic qui
     *   le suit (moins d'une seconde après) déclenche la demande. À la souris,
     *   aucun `touchend` : un ordinateur n'est jamais mis en plein écran.
     * - La demande part APRÈS le traitement du clic (écoute en capture sur la
     *   fenêtre, qu'aucun élément ne peut arrêter, puis `setTimeout`) : la
     *   table sous le doigt est déjà ouverte quand la page grandit et que le
     *   plan change d'échelle ; le clic ne peut pas tomber sur une autre
     *   table. Rien n'est arrêté ni empêché.
     * - Sortie du plein écran (bouton retour d'Android, rechargement) : le
     *   toucher suivant le redemande. */
    aitePleinEcranAuToucher() {
        if (this.aiteEcouteToucher) {
            return;
        }
        let dernierToucher = 0;
        this.aiteEcouteToucher = () => {
            dernierToucher = Date.now();
        };
        this.aiteEcouteClic = () => {
            if (this.aiteActif && Date.now() - dernierToucher < 1000) {
                dernierToucher = 0;
                setTimeout(() => demanderPleinEcran(), 0);
            }
        };
        document.addEventListener("touchend", this.aiteEcouteToucher, {
            capture: true,
            passive: true,
        });
        window.addEventListener("click", this.aiteEcouteClic, { capture: true, passive: true });
    },

    // ------------------------------------------------------------------
    // Les droits : même algorithme que regles.autorise (Python)
    // ------------------------------------------------------------------

    /** Vrai si le niveau de `employe` suffit pour `geste`, d'après le
     * tableau reçu du serveur (`session._aite_droits`). Inconnu → faux. */
    aiteEmployePeut(employe, geste) {
        const niveaux = this.session?._aite_niveaux || [];
        const requis = (this.session?._aite_droits || {})[geste];
        const rang = niveaux.indexOf(employe?._aite_niveau);
        return Boolean(requis) && rang >= 0 && rang >= niveaux.indexOf(requis);
    },

    /** Droit de l'employé identifié sur le poste ; faux sans employé. Hors
     * mode, rien n'est réservé : vrai (le bouton d'ardoise d'aite_pos_credit
     * reste ainsi affiché sur les autres caisses). */
    aitePeut(geste) {
        if (!this.aiteActif) {
            return true;
        }
        if (this.aiteGardee && this.aiteGesteDeResponsable(geste)) {
            return false; // identification gardée : le code est redemandé
        }
        return this.aiteEmployePeut(this.cashier, geste);
    },

    /** Vrai si `geste` demande un responsable (chef de salle et au-dessus,
     * `session._aite_niveau_responsable`). Voir utils/identification.js. */
    aiteGesteDeResponsable(geste) {
        return gesteDeResponsable(
            geste,
            this.session?._aite_droits,
            this.session?._aite_niveaux,
            this.session?._aite_niveau_responsable || "superviseur"
        );
    },

    // ------------------------------------------------------------------
    // Garder l'employé identifié (demande du Messager du 19/12/2026)
    // ------------------------------------------------------------------

    /** Les minutes du réglage de la caisse (0 : le code à chaque table). */
    get aiteMinutesGardees() {
        return this.aiteActif ? minutesGardees(this.config.aite_delai_identification) : 0;
    },

    /** Vrai si le retour au plan garde l'employé (réglage au-delà de 0). */
    get aiteGarderIdentification() {
        return this.aiteMinutesGardees > 0;
    },

    /** Le plan montre l'employé gardé, son nom et le cadenas. */
    get aitePlanIdentifie() {
        return Boolean(this.aiteGarderIdentification && this.cashier);
    },

    /** Le bouton d'un geste est montré : la personne identifiée a le droit,
     * ou l'aurait en retapant son code (identification gardée) ; le geste
     * passe alors par `aiteConfirmerResponsable`. */
    aitePeutApresCode(geste) {
        return (
            this.aitePeut(geste) ||
            Boolean(this.aiteActif && this.aiteGardee && this.aiteEmployePeut(this.cashier, geste))
        );
    },

    /** Un geste de responsable avec une identification gardée : le code est
     * redemandé (la personne qui le tape devient l'employé du poste, avec une
     * visite à code). Sinon, le droit de la personne identifiée. Rend vrai si
     * le geste est permis, faux s'il ne l'est pas (le refus est à dire par
     * l'appelant), `null` si la fenêtre du code a été fermée (« Retour » :
     * rien à dire). */
    async aiteConfirmerResponsable(geste, titre) {
        if (!this.aiteActif) {
            return true;
        }
        if (this.aiteGardee && this.aiteGesteDeResponsable(geste)) {
            const avant = this.cashier;
            const employe = await this.aiteIdentifier({
                titre: titre || TITRES.prendreLaMain,
                sousTitre: TEXTES.codeRedemande,
            });
            if (!employe) {
                return null;
            }
            if (employe.id !== avant?.id) {
                this.aiteApresPriseEnMain();
            }
        }
        return this.aitePeut(geste);
    },

    /** La fin d'une visite sur le plan (retour au plan, fin d'un geste du
     * menu) : à 0, le poste se verrouille (comme avant) ; au-delà, l'employé
     * est gardé, sans son code (`aiteGardee`). L'addition quittée a déjà été
     * enregistrée par l'appelant. */
    aiteFinDeVisite() {
        if (this.aitePlanIdentifie) {
            this.aiteCodeVisite = null;
            this.aiteGardee = true;
        } else {
            this.aiteVerrouiller();
        }
    },

    /** Le nom de l'employé gardé, touché sur le plan : un autre employé (ou
     * le même) tape son code et devient l'employé du poste. */
    async aitePrendreLaMain() {
        const employe = await this.aiteIdentifier({ titre: TITRES.prendreLaMain });
        if (employe) {
            this.aiteApresPriseEnMainParLeNom();
        }
        return employe;
    },

    /** Après une prise de main par le nom (bouton du nom sur le plan, nom de
     * la barre du haut). Sur le plan, hors « Déplacer ou réunir », avec
     * « Garder l'employé identifié » au-delà de 0 : la visite finit aussitôt
     * (`aiteFinDeVisite`) — le nom est gardé, le code tapé est oublié. Sans
     * cela, le plan restait identifié avec ce code en mémoire, et la
     * personne suivante qui touchait une table avait, sans code, les droits
     * de responsable de qui avait pris la main (annuler ce qui est parti,
     * espèces, remboursement, prix, fermeture). Ailleurs, l'écran affiché
     * repasse par les contrôles du point de passage
     * (`aiteApresPriseEnMain`). */
    aiteApresPriseEnMainParLeNom() {
        if (
            this.aiteActif &&
            this.aitePlanIdentifie &&
            this.mainScreen.component?.name === "FloorScreen" &&
            !this.isOrderTransferMode
        ) {
            this.aiteFinDeVisite();
            return;
        }
        this.aiteApresPriseEnMain();
    },

    /** « Mettre sur ardoise » (aite_pos_credit) : comme le mode d'ardoise
     * de l'écran de paiement, un manager gardé retape son code. Rend vrai si
     * le geste est permis. */
    async aiteConfirmerArdoise() {
        return Boolean(await this.aiteConfirmerResponsable("ardoise", TITRES.ardoise));
    },

    /** Le cadenas « Verrouiller » du plan : l'addition en cours est
     * enregistrée au nom de qui l'a remplie, puis le plan est verrouillé ; la
     * table suivante redemande le code. */
    aiteVerrouillerMaintenant() {
        this.dialog.closeAll();
        this.showScreen("FloorScreen");
        this.aiteVerrouiller();
    },

    // ------------------------------------------------------------------
    // Identifier, verrouiller
    // ------------------------------------------------------------------

    aiteEmployeParCode(code) {
        const empreinte = Sha1.hash(code);
        return this.models["hr.employee"].find((employe) => employe._pin === empreinte);
    },

    /** Ouvre la fenêtre du code, sans identifier personne. `verifier(employe,
     * code)`, s'il est donné, peut refuser la personne : la fenêtre reste
     * alors ouverte pour un autre code. `personnes(employe)`, s'il est donné,
     * est appelé une fois le code reconnu : s'il rend un titre, la même
     * fenêtre passe à l'étape « personnes » (table libre) ; s'il rend un
     * nombre (table libre d'une salle qui ne le demande pas), la fenêtre se
     * ferme sur ce nombre, sans étape. Rend
     * `{employe, code, personnes}`, ou faux (« Retour »). Une seule fenêtre à
     * la fois : un second appel pendant qu'elle est ouverte rend faux. */
    async aiteDemanderCode({ titre, sousTitre = "", verifier = null, personnes = null } = {}) {
        if (this.aiteIdentificationEnCours) {
            return false;
        }
        this.aiteIdentificationEnCours = true;
        try {
            const resultat = await makeAwaitable(this.dialog, AiteCodePopup, {
                titre: titre || TITRES.prendreLaMain,
                sousTitre,
                reconnaitre: async (code) => {
                    const employe = this.aiteEmployeParCode(code);
                    if (!employe) {
                        return MESSAGES.R1;
                    }
                    if (verifier && !(await verifier(employe, code))) {
                        return false;
                    }
                    return employe;
                },
                ...(personnes ? { etapePersonnes: personnes } : {}),
            });
            return resultat?.employe ? resultat : false;
        } finally {
            this.aiteIdentificationEnCours = false;
        }
    },

    /** La fenêtre du code ; la personne reconnue devient l'employé du poste
     * (`aiteDevenir`). Rend l'employé, ou faux (« Retour »). */
    async aiteIdentifier(options = {}) {
        const resultat = await this.aiteDemanderCode(options);
        if (!resultat) {
            return false;
        }
        await this.aiteDevenir(resultat.employe, resultat.code);
        return resultat.employe;
    },

    /** `employe` devient l'employé du poste (`set_cashier`) et son code est
     * gardé jusqu'au verrou suivant (T3). Si une autre personne était
     * identifiée, l'addition en cours est d'abord enregistrée à son nom
     * (T19) : ce qu'elle a saisi ne passe pas au nom de la suivante. */
    async aiteDevenir(employe, code) {
        if (this.cashier && this.cashier.id !== employe.id) {
            await this.aiteQuitterAddition();
        }
        this.set_cashier(employe);
        this.aiteCodeVisite = code;
        this.aiteGardee = false;
    },

    /** L'étape « personnes » seule (bouton « 4 personnes », table libre
     * touchée depuis l'écran de commande, part portée sur une table libre,
     * numéro tapé) : rend un entier ≥ 1, ou faux (« Retour »). */
    async aiteDemanderPersonnes(titre) {
        if (this.aiteIdentificationEnCours) {
            return false;
        }
        this.aiteIdentificationEnCours = true;
        try {
            const resultat = await makeAwaitable(this.dialog, AiteCodePopup, {
                titre,
                etape: "personnes",
            });
            return resultat?.personnes || false;
        } finally {
            this.aiteIdentificationEnCours = false;
        }
    },

    /** Vrai si la salle de la table demande le nombre de personnes (case
     * « Demander le nombre de personnes » du plan de salle, cochée d'office) ;
     * faux pour une table d'une salle où elle est décochée (au Messager, la
     * salle « À emporter »). Voir utils/personnes.js. */
    aiteDemandePersonnes(table) {
        return salleDemandePersonnes(table);
    },

    /** Le bouton « {p} personnes » de l'écran de commande est montré (pour
     * une table d'une salle qui ne demande pas le nombre de personnes,
     * seulement pour corriger une addition de plus d'une personne). Voir
     * utils/personnes.js. */
    aiteBoutonPersonnes(order) {
        return boutonPersonnesVisible(order);
    },

    /** Le nombre de personnes après `aiteEtapePersonnes`, hors de la fenêtre
     * du code : demandé seul si c'est un titre, tel quel si c'est le nombre
     * d'office d'une salle qui ne le demande pas. Rend faux pour « Retour ». */
    async aitePersonnesDeLEtape(etape) {
        return typeof etape === "number" ? etape : this.aiteDemanderPersonnes(etape);
    },

    // ------------------------------------------------------------------
    // L'addition enregistrée au nom de qui l'a remplie (T19)
    // ------------------------------------------------------------------

    /** Vrai si l'addition a changé depuis son dernier enregistrement sur le
     * serveur (ou n'y a jamais été enregistrée alors qu'elle est ouverte). */
    aiteAModifier(order) {
        if (!order || order.finalized) {
            return false;
        }
        if (typeof order.id !== "number") {
            return Boolean(order.isBooked || order.lines.length);
        }
        const commandes = this.models.commands || {};
        // La file « update » de l'addition n'est vidée après l'envoi que
        // depuis Odoo 18 du 18/04/2025 (`clearCommands`, commit 70841f1fa) ;
        // avant, elle garde l'addition pour toujours et ne dit donc rien.
        const fileVidee = typeof order.clearCommands === "function";
        if (
            this.pendingOrder.write.has(order.id) ||
            (fileVidee && commandes["pos.order"]?.update.has(order.id)) ||
            this.aiteCommandeEnAttente(order, "delete", "lines") ||
            this.aiteCommandeEnAttente(order, "unlink", "lines")
        ) {
            return true;
        }
        return order.lines.some(
            (line) =>
                typeof line.id !== "number" || commandes["pos.order.line"]?.update.has(line.id)
        );
    },

    /** Une ligne retirée de l'addition attend-elle d'être envoyée au serveur ?
     * `getCommand` n'existe que dans les versions récentes d'Odoo 18 : sur une
     * version plus ancienne (constaté en production : « order.getCommand is not
     * a function » en touchant l'onglet d'une part « 1B »), on lit la même
     * file de commandes directement ; si elle a une autre forme, on répond
     * « oui » : l'addition est renvoyée au serveur, ce qui est sans effet si
     * rien n'a changé. Avant Odoo 18 du 18/04/2025 (commit 70841f1fa), la
     * file range les retraits sous le seul nom du champ (« lines »), pour
     * toutes les additions à la fois : un retrait en attente sur l'une
     * répond « oui » pour toutes (un envoi de trop, sans effet). */
    aiteCommandeEnAttente(order, commande, champ) {
        if (typeof order.getCommand === "function") {
            return order.getCommand(commande, champ);
        }
        const file = this.models.commands?.[order.model?.modelName || "pos.order"]?.[commande];
        if (file && typeof file.has === "function") {
            return file.has(`${champ}_${order.id}`) || file.has(champ);
        }
        return true;
    },

    /** Attend la fin d'une synchronisation déjà en cours de l'addition : Odoo
     * écarterait la suivante (`syncAllOrders` ne reprend pas une addition en
     * cours d'envoi). */
    async aiteAttendreSynchro(order) {
        const fin = Date.now() + 10000;
        while (order && this.syncingOrders.has(order.id) && Date.now() < fin) {
            await new Promise((resolve) => setTimeout(resolve, 50));
        }
    },

    /** Enregistre l'addition sur le serveur, au nom de la personne identifiée
     * à l'instant de l'appel (`employe`) : le serveur écrit le journal des
     * saisies à ce nom. `deplacement` : division ou réunion en cours (ni
     * saisie, ni retrait). */
    async aiteSynchroniser(
        order,
        { employe = this.cashier, deplacement = this.aiteDeplacementEnCours } = {}
    ) {
        if (!order) {
            return;
        }
        const context = {
            aite_employee_id: employe?.id || false,
            aite_deplacement: Boolean(deplacement),
        };
        await this.aiteAttendreSynchro(order);
        return this.syncAllOrders({ orders: [order], context });
    },

    /** Avant tout verrou, tout changement d'addition courante et toute
     * nouvelle identification : l'addition quittée, si elle a changé, est
     * enregistrée au nom de la personne identifiée à l'instant de l'appel
     * (T19), même si le poste se verrouille aussitôt après. Une
     * synchronisation déjà en cours est d'abord attendue : si elle a tout
     * emporté, rien n'est renvoyé. */
    async aiteQuitterAddition(order = this.get_order()) {
        if (!this.aiteActif || !this.aiteAModifier(order)) {
            return;
        }
        const employe = this.cashier || null; // pris à l'appel, avant tout verrou
        await this.aiteAttendreSynchro(order);
        if (!this.aiteAModifier(order)) {
            return;
        }
        return this.aiteSynchroniser(order, { employe, deplacement: false });
    },

    /** L'addition courante change (onglet, liste des commandes, sélecteur
     * « Table », numéro tapé, « + », prise de la table suivante) : celle qu'on
     * quitte est enregistrée au nom de la personne identifiée (T19, revue de
     * l'incrément 3). Sinon elle partirait plus tard, avec la synchronisation
     * de toutes les additions d'Odoo, au nom de la personne identifiée à ce
     * moment-là. Rien pendant « Déplacer ou réunir » ni une division, qui
     * enregistrent elles-mêmes ce qui a été saisi avant le déplacement ; rien
     * sur le plan verrouillé (l'addition a été enregistrée au verrou). */
    aiteAvantChangementDAddition(nouvelle) {
        const precedente = this.get_order();
        if (
            this.aiteActif &&
            this.cashier &&
            precedente &&
            precedente.uuid !== nouvelle?.uuid &&
            !this.aiteDeplacementEnCours &&
            !this.isOrderTransferMode
        ) {
            this.aiteQuitterAddition(precedente);
        }
    },

    set_order(order) {
        this.aiteAvantChangementDAddition(order);
        return super.set_order(...arguments);
    },

    add_new_order() {
        this.aiteAvantChangementDAddition(null);
        return super.add_new_order(...arguments);
    },

    /** La personne identifiée et le déplacement en cours, envoyés avec chaque
     * synchronisation (journal des saisies). Une valeur passée par l'appelant
     * (`aiteSynchroniser`) l'emporte. */
    getSyncAllOrdersContext(orders, options = {}) {
        const context = super.getSyncAllOrdersContext(...arguments);
        if (!this.aiteActif) {
            return context;
        }
        return {
            aite_employee_id: this.cashier?.id || false,
            aite_deplacement: Boolean(this.aiteDeplacementEnCours),
            ...context,
        };
    },

    aiteVerrouiller() {
        this.reset_cashier();
        this.aiteCodeVisite = null;
        this.aiteGardee = false;
    },

    /** Verrouille si le poste est sur le plan (hors « Déplacer ou
     * réunir ») : après un geste fait depuis le plan (espèces, rapport,
     * fermeture abandonnée, ouverture), le plan ne reste jamais au nom de
     * quelqu'un. Avec « Garder l'employé identifié » au-delà de 0, la visite
     * finit seulement : l'employé est gardé, sans son code
     * (`aiteFinDeVisite`). */
    aiteVerrouillerSurPlan() {
        if (
            this.aiteActif &&
            this.mainScreen.component?.name === "FloorScreen" &&
            !this.isOrderTransferMode
        ) {
            this.aiteFinDeVisite();
        }
    },

    /** Un geste du menu ≡ : demande le code si personne n'est identifié,
     * refuse sans le droit (`refus`), puis lance `action`. Verrouille ensuite
     * si le poste est sur le plan. */
    async aiteGeste({ titre, geste, refus, action }) {
        this.aiteGestesEnCours = (this.aiteGestesEnCours || 0) + 1;
        try {
            if (!this.cashier && !(await this.aiteIdentifier({ titre }))) {
                return;
            }
            // Identification gardée et geste de responsable : le code d'abord.
            if (this.aiteGardee && this.aiteGesteDeResponsable(geste)) {
                if (!(await this.aiteIdentifier({ titre, sousTitre: TEXTES.codeRedemande }))) {
                    return;
                }
            }
            if (!this.aitePeut(geste)) {
                this.notification.add(refus, { type: "danger" });
                return;
            }
            return await action();
        } finally {
            this.aiteGestesEnCours--;
            this.aiteFinDeGeste();
        }
    },

    /** Fin d'un geste (ou d'une fenêtre ouverte par un geste) : verrouille le
     * plan, sauf si un autre geste a commencé entre-temps (la fenêtre de
     * fermeture ferme tout puis se rouvre après une sortie d'espèces) ;
     * `abandon`, s'il est donné, est alors appelé aussi. */
    aiteFinDeGeste(abandon = null) {
        setTimeout(() => {
            if (!this.aiteGestesEnCours) {
                abandon?.();
                this.aiteVerrouillerSurPlan();
            }
        }, 0);
    },

    /** La fenêtre d'ouverture ou de fermeture est abandonnée : le code tapé
     * n'autorise plus rien sur le serveur (`aite_abandonner_code`). Hors
     * connexion, l'autorisation reste ; elle ne sert qu'à la fenêtre
     * suivante, qui redemande le code. */
    aiteAbandonnerCode() {
        this.data
            .call("pos.session", "aite_abandonner_code", [[this.session.id]])
            .catch((erreur) => {
                if (!(erreur instanceof ConnectionLostError)) {
                    throw erreur;
                }
            });
    },

    /** Requête à code vérifiée par le serveur (ouverture, fermeture). Rend
     * la réponse, ou faux après avoir affiché le refus (R1, R3, R13), ou R27
     * hors connexion. */
    async aiteRequeteCode(methode, code, geste) {
        let reponse;
        try {
            reponse = await this.data.call("pos.session", methode, [[this.session.id], code]);
        } catch (erreur) {
            if (erreur instanceof ConnectionLostError) {
                this.notification.add(MESSAGES.R27(geste), { type: "danger" });
                return false;
            }
            if (erreur instanceof RPCError && erreur.data?.message) {
                this.notification.add(erreur.data.message, { type: "danger" });
                return false;
            }
            throw erreur;
        }
        if (reponse?.erreur) {
            this.notification.add(reponse.erreur, { type: "danger" });
            return false;
        }
        return reponse;
    },

    // ------------------------------------------------------------------
    // Le plan verrouillé, écran de repos
    // ------------------------------------------------------------------

    get firstScreen() {
        const ecran = super.firstScreen;
        return this.aiteActif ? "FloorScreen" : ecran;
    },

    /** Point de passage unique. Synchrone : quand un code est à demander (ou
     * l'état de la caisse à relire), la fenêtre est lancée, `false` est rendu,
     * puis l'écran est rouvert par le même chemin une fois la personne
     * identifiée. La fenêtre s'ouvre après la pile en cours : les onglets
     * d'Odoo appellent `dialog.closeAll()` juste après `showScreen`, ce qui
     * la refermerait aussitôt (OrderTabs.selectFloatingOrder). */
    showScreen(name, props) {
        if (!this.aiteActif) {
            return super.showScreen(...arguments);
        }
        if (name === "SaverScreen") {
            return false; // plus d'écran de veille : le plan reste affiché
        }
        if (name === "LoginScreen") {
            name = "FloorScreen";
            props = undefined;
        }
        if (name === "FloorScreen") {
            if (!this.isOrderTransferMode) {
                // L'addition quittée est enregistrée au nom de qui l'a remplie
                // (la personne est prise à l'appel), puis le poste se verrouille
                // (ou, réglage « Garder l'employé identifié » au-delà de 0,
                // garde l'employé sans son code).
                this.aiteQuitterAddition();
                this.aiteFinDeVisite();
                this.aiteOublierGroupesVides();
            }
            return super.showScreen(name, props);
        }
        if (!ECRANS_A_CODE.includes(name)) {
            return super.showScreen(name, props);
        }
        // Avant l'ouverture de la caisse, pas d'écran de commande ni de
        // paiement (R3), quel que soit le chemin (numéro tapé dans « Table »,
        // onglet) ; l'état est relu sur le serveur (un autre poste a pu
        // ouvrir la caisse).
        if (name !== "TicketScreen" && this.session.state === "opening_control") {
            this.aiteCaisseOuverte().then((ouverte) => {
                if (ouverte) {
                    this.showScreen(name, props);
                } else {
                    this.notification.add(MESSAGES.R3, { type: "danger" });
                    this.aiteOublierAdditionVide();
                    this.showScreen("FloorScreen");
                }
            });
            return false;
        }
        const order = this.get_order();
        if (!this.cashier) {
            Promise.resolve()
                .then(() => this.aiteIdentifier({ titre: this.aiteTitreEcran(name, order) }))
                .then((employe) => {
                    if (employe) {
                        this.showScreen(name, props);
                    }
                });
            return false;
        }
        const permis = this.aiteEcranPermis(name, order);
        if (permis !== name) {
            return this.showScreen(permis);
        }
        if (name === "ProductScreen") {
            this.aiteRafraichirStock(); // sans attendre (T20)
        }
        return super.showScreen(name, props);
    },

    /** Les contrôles du point de passage pour la personne identifiée : rend
     * l'écran à afficher à la place de `name` (ou `name`).
     * - Q19 : la table d'un collègue (« ouverte par » arrive à
     *   l'incrément 3) → R4, le plan ;
     * - l'écran de paiement sans le droit d'encaisser (écran mémorisé sur
     *   l'addition, onglet, liste des commandes, prise de main) → l'écran de
     *   commande. */
    aiteEcranPermis(name, order) {
        const ouvertePar = order?.aite_ouverte_par_id;
        if (ouvertePar && ouvertePar.id !== this.cashier.id && !this.aitePeut("table_collegue")) {
            const message = this.aiteEstVenteSansTable(order)
                ? MESSAGES.R4vente(order.getFloatingOrderName(), ouvertePar.name)
                : MESSAGES.R4(this.aiteNomAddition(order), ouvertePar.name);
            this.notification.add(message, { type: "danger" });
            return "FloorScreen";
        }
        if (name === "PaymentScreen" && !this.aitePeut("encaisser")) {
            return "ProductScreen";
        }
        return name;
    },

    /** Prise en main par le nom en haut : l'écran affiché repasse par les
     * contrôles du point de passage pour la nouvelle personne (une serveuse
     * qui reprend la main sur le paiement revient à l'écran de commande). */
    aiteApresPriseEnMain() {
        const ecran = this.mainScreen.component?.name;
        if (!this.aiteActif || !this.cashier || !ECRANS_A_CODE.includes(ecran)) {
            return;
        }
        const permis = this.aiteEcranPermis(ecran, this.get_order());
        if (permis !== ecran) {
            this.showScreen(permis);
        }
    },

    /** Vrai si la caisse est ouverte. Le poste peut la croire fermée alors
     * qu'un autre poste l'a ouverte : l'état est alors relu sur le serveur,
     * et mis à jour sur ce poste. Hors connexion : l'état connu du poste. */
    async aiteCaisseOuverte() {
        if (this.session.state !== "opening_control") {
            return true;
        }
        try {
            const [session] = await this.data.call("pos.session", "read", [
                [this.session.id],
                ["state"],
            ]);
            if (session && session.state !== "opening_control") {
                this.session.state = session.state;
                return true;
            }
        } catch (erreur) {
            if (!(erreur instanceof ConnectionLostError)) {
                throw erreur;
            }
        }
        return false;
    },

    /** Après R3 : l'addition sans table créée par un numéro tapé, vide et
     * jamais enregistrée, ne reste pas dans les onglets. */
    aiteOublierAdditionVide() {
        const order = this.get_order();
        if (order && !order.table_id && !order.lines.length && typeof order.id !== "number") {
            this.removeOrder(order, false);
        }
    },

    aiteNomAddition(order) {
        return (
            order?.table_id?.table_number ??
            order?.getFloatingOrderName?.() ??
            order?.floating_order_name ??
            ""
        );
    },

    /** Une vente sans table (« + ») : ni table, ni nom (numéro tapé, part
     * « 12B »), ni personne. Son onglet porte son numéro de suivi, qu'Odoo
     * donne à toute addition : ce n'est pas un numéro de table (revue de
     * l'incrément 3). */
    aiteEstVenteSansTable(order) {
        return Boolean(
            order &&
                !order.table_id &&
                !order.floating_order_name &&
                !order.aite_origine_uuid &&
                !(order.customer_count >= 1)
        );
    },

    /** Les additions d'une table divisée (constat du client, table 7B) :
     * l'origine et toutes ses parts — parts de parts comprises — encore
     * ouvertes dans la session, dans l'ordre de création. Sans division,
     * l'addition seule.
     *
     * - Le groupe : `aite_groupe_uuid`, posé à la division (la première
     *   addition divisée), le même pour 12B et 12BB ; il ne dépend pas de ce
     *   que le poste a chargé (12B payée puis la page rechargée : 12BB reste
     *   avec 12). Une part plus ancienne, sans groupe, remonte la chaîne
     *   `aite_origine_uuid` jusqu'à une addition sans origine ou qui n'est
     *   plus sur le poste.
     * - La table : celle de la première addition ouverte du groupe qui a une
     *   table (l'origine). Une part portée sur une autre table devient
     *   l'addition de cette table : elle quitte le groupe, seule. */
    aiteAdditionsDuGroupe(order) {
        if (!order) {
            return [];
        }
        const additions = this.models["pos.order"].getAll();
        const parUuid = new Map(additions.map((o) => [o.uuid, o]));
        const cle = (addition) => {
            if (addition.aite_groupe_uuid) {
                return addition.aite_groupe_uuid;
            }
            const vues = new Set();
            let uuid = addition.uuid;
            let courante = addition;
            while (courante?.aite_origine_uuid && !vues.has(uuid)) {
                vues.add(uuid);
                uuid = courante.aite_origine_uuid;
                courante = parUuid.get(uuid);
            }
            return courante?.aite_groupe_uuid || uuid;
        };
        const sienne = cle(order);
        const session = order.session_id?.id;
        // L'ordre de création : le numéro du serveur ; une addition pas encore
        // enregistrée vient après, dans l'ordre où le poste l'a créée.
        const rang = (o) => (typeof o.id === "number" ? o.id : Infinity);
        const membres = additions
            .filter(
                (o) =>
                    o === order ||
                    (!o.finalized && o.session_id?.id === session && cle(o) === sienne)
            )
            .sort((a, b) => rang(a) - rang(b));
        const tableDuGroupe = membres.find((o) => o.table_id)?.table_id?.id;
        if (order.table_id && order.table_id.id !== tableDuGroupe) {
            return [order];
        }
        return membres.filter((o) => !o.table_id || o.table_id.id === tableDuGroupe);
    },

    /** Entre deux rendus de tickets (`renderer.toHtml`) : le conteneur de
     * rendu d'Odoo se vide après chaque ticket ; un second ticket demandé
     * dans la même image d'écran n'est jamais monté (le conteneur ne voit pas
     * le changement) et la promesse ne se résout pas. On laisse passer deux
     * images d'écran. */
    async aiteAttendreRendu() {
        for (let i = 0; i < 2; i++) {
            await new Promise((resolve) => requestAnimationFrame(() => setTimeout(resolve)));
        }
    },

    /** Le titre de la fenêtre des additions : la table du groupe
     * (« Les additions de la table 5 ») ; sans table (l'origine payée), les
     * noms des additions (« Les additions 3B, 3C ») : une part n'est pas une
     * table. */
    aiteTitreDesAdditions(orders) {
        const surLePlan = orders.find((o) => o.table_id);
        return surLePlan
            ? TITRES.additions(this.aiteNomAddition(surLePlan))
            : TITRES.additionsSansTable(orders.map((o) => this.aiteNomAddition(o)));
    },

    aiteTitreEcran(name, order) {
        if (name === "TicketScreen") {
            return TITRES.commandes;
        }
        if (this.aiteEstVenteSansTable(order)) {
            return TITRES.venteSansTable(order.getFloatingOrderName());
        }
        const numero = this.aiteNomAddition(order);
        return numero ? TITRES.table(numero) : TITRES.prendreLaMain;
    },

    async showLoginScreen() {
        if (!this.aiteActif) {
            return super.showLoginScreen(...arguments);
        }
        // Le cadenas et le « Retour » du contrôle d'ouverture d'Odoo mènent
        // au plan verrouillé, même quand l'employé est gardé.
        this.showScreen("FloorScreen");
        this.aiteVerrouiller();
        this.dialog.closeAll();
    },

    /** Un rechargement de la page verrouille : on ne reprend pas l'employé
     * gardé par le navigateur. */
    _getConnectedCashier() {
        if (this.aiteActif) {
            return false;
        }
        return super._getConnectedCashier(...arguments);
    },

    /** Une seule étape : après 5 minutes sans toucher l'écran, fenêtres
     * fermées et retour au plan verrouillé (T10 ; écart à Q17, partie 0.4).
     * Le délai d'Odoo (3 minutes, restaurant) et l'écran de veille
     * disparaissent. Exception : l'écran de paiement avec un paiement
     * commencé. Avec « Garder l'employé identifié » au-delà de 0, le délai
     * est celui du réglage (un seul délai, qui verrouille aussi l'employé
     * gardé). */
    get idleTimeout() {
        if (!this.aiteActif) {
            return super.idleTimeout;
        }
        return [
            {
                timeout: delaiInactivite(
                    this.config.aite_delai_identification,
                    this.session._aite_delai_retour_plan
                ),
                action: () => this.aiteRetourAuPlanSansActivite(),
            },
        ];
    },

    aiteRetourAuPlanSansActivite() {
        const ecran = this.mainScreen.component?.name;
        if (ecran === "PaymentScreen" && this.get_order()?.payment_ids?.length) {
            return false;
        }
        if (this.aiteAnnulationEnvoi) {
            return false; // une annulation en cours d'envoi au serveur (partie 1.3)
        }
        this.dialog.closeAll();
        if (this.isOrderTransferMode) {
            // Le déplacement est abandonné : la table touchée ensuite sur le
            // plan ne recevra pas l'addition (transferOrder).
            this.aiteTransfertAbandonne = true;
            this.isOrderTransferMode = false;
        }
        this.showScreen("FloorScreen");
        this.aiteVerrouiller(); // l'employé gardé aussi
        return false; // la minuterie d'Odoo ne passe pas en « inactif »
    },

    // ------------------------------------------------------------------
    // Garde-fous : sans employé identifié, pos_hr lit `cashier._role` et
    // `cashier.user_id` (menu ≡ ouvert sur le plan verrouillé)
    // ------------------------------------------------------------------

    get employeeIsAdmin() {
        if (this.aiteActif && (!this.cashier || this.aiteGardee)) {
            // Identification gardée : ni prix, ni Backend, sans le code.
            return false;
        }
        if (this.aiteActif) {
            // Odoo 18 publié avant le 07/04/2025 (commit 3027a3b55) tient
            // aussi pour « admin » l'employé lié au compte de la tablette :
            // un serveur y aurait le prix, le Backend et les tickets. Comme
            // les versions récentes : le rôle « manager » seul.
            return this.cashier._role === "manager";
        }
        return super.employeeIsAdmin;
    },

    get_cashier_user_id() {
        if (this.aiteActif && !this.cashier) {
            return null;
        }
        return super.get_cashier_user_id(...arguments);
    },

    cashierHasPriceControlRights() {
        if (this.aiteActif && (!this.cashier || this.aiteGardee)) {
            return false;
        }
        return super.cashierHasPriceControlRights(...arguments);
    },

    // ------------------------------------------------------------------
    // Les gestes réservés
    // ------------------------------------------------------------------

    /** Le matin : la fenêtre du code s'ouvre d'elle-même à l'affichage du
     * plan (Odoo appelle cette méthode au montage du plan), et le bouton du
     * bandeau « Ouvrir la caisse » la rappelle. Le serveur vérifie le code
     * (`aite_ouvrir_caisse` ; R3, R27) ; puis vient le contrôle d'ouverture
     * d'Odoo (fond de caisse) ; à sa fermeture, le plan se verrouille
     * (opening_control_popup.js ; avec « Garder l'employé identifié », la
     * personne qui a ouvert reste identifiée : aiteFinDeVisite). Rien hors
     * du plan. Une caisse déjà ouverte
     * par un autre poste ne redemande rien : l'état est relu sur le serveur
     * avant la fenêtre, et le serveur le dit aussi au code tapé. */
    async openOpeningControl() {
        if (!this.aiteActif) {
            return super.openOpeningControl(...arguments);
        }
        if (
            this.session.state !== "opening_control" ||
            this.aiteOuvertureEnCours ||
            this.mainScreen.component?.name !== "FloorScreen"
        ) {
            return;
        }
        this.aiteOuvertureEnCours = true;
        try {
            this.aiteVerrouiller();
            if (await this.aiteCaisseOuverte()) {
                return;
            }
            let reponse = null;
            const employe = await this.aiteIdentifier({
                titre: TITRES.ouvrir,
                verifier: async (_employe, code) =>
                    (reponse = await this.aiteRequeteCode(
                        "aite_ouvrir_caisse",
                        code,
                        "ouvrir la caisse"
                    )),
            });
            if (!employe) {
                return;
            }
            if (reponse?.deja_ouverte) {
                this.session.state = "opened";
                this.aiteVerrouiller();
                return;
            }
            this.hasLoggedIn = true;
            return super.openOpeningControl(...arguments);
        } finally {
            this.aiteOuvertureEnCours = false;
        }
    },

    /** Fermer la caisse : le code d'un chef de salle ou du manager, vérifié
     * par le serveur (`aite_fermer_caisse` ; R13, R27), puis la fenêtre de
     * fermeture d'Odoo. Le code déjà tapé pendant la visite sert s'il en a
     * le droit (une seule saisie, T3). */
    async closeSession() {
        if (!this.aiteActif) {
            return super.closeSession(...arguments);
        }
        // Le compteur retient le verrou du plan pendant que cette méthode
        // tourne ; une fois ouverte, la fenêtre de fermeture le retient à son
        // tour et verrouille le plan à sa disparition (closing_popup.js).
        this.aiteGestesEnCours = (this.aiteGestesEnCours || 0) + 1;
        let fenetreOuverte = false;
        try {
            const verifier = (_employe, code) =>
                this.aiteRequeteCode("aite_fermer_caisse", code, "fermer la caisse");
            let autorise;
            if (this.cashier && this.aiteCodeVisite && this.aitePeut("fermer_caisse")) {
                autorise = await verifier(this.cashier, this.aiteCodeVisite);
            } else {
                autorise = await this.aiteIdentifier({ titre: TITRES.fermer, verifier });
            }
            if (!autorise) {
                return;
            }
            const resultat = await super.closeSession(...arguments);
            fenetreOuverte = true;
            return resultat;
        } finally {
            this.aiteGestesEnCours--;
            if (!fenetreOuverte) {
                this.aiteFinDeGeste();
            }
        }
    },

    /** Le rapport avant fermeture (18.0.1.0.26) : le menu ≡ et la fenêtre
     * de fermeture. Le rapport vient du serveur
     * (`pos.session.aite_rapport_fermeture`), qui vérifie le code d'un chef
     * de salle ou du manager (droit « rapport_fermeture ») ; hors connexion,
     * la caisse le dit (`MESSAGES.rapportHorsLigne`).
     *
     * - menu ≡ : le code déjà tapé pendant la visite sert s'il en a le
     *   droit, sinon la fenêtre du code (le serveur juge le code ; un refus
     *   laisse la fenêtre ouverte pour un autre code) ;
     * - fenêtre de fermeture (`depuisFermeture`) : le code de la personne qui
     *   ferme (déjà vérifié pour la fermeture), sans le retaper ; si cette
     *   autorisation a plus d'une heure, le serveur demande le code
     *   (`code_requis`) et la fenêtre du code s'ouvre.
     *
     * Avant la requête, les additions de la tablette sont envoyées ; celles
     * qui n'ont pas pu l'être sont comptées et écrites en tête du rapport. */
    async aiteRapportFermeture({ depuisFermeture = false } = {}) {
        if (!this.aiteActif) {
            return;
        }
        if (this.data.network?.offline) {
            this.notification.add(MESSAGES.rapportHorsLigne, { type: "danger" });
            return;
        }
        this.aiteGestesEnCours = (this.aiteGestesEnCours || 0) + 1;
        try {
            const enAttente = await this.aiteAdditionsEnAttente();
            let reponse = null;
            const demander = async (_employe, code) => {
                reponse = await this.aiteRequeteRapport(code, enAttente);
                return Boolean(reponse);
            };
            let parCode = !depuisFermeture;
            if (depuisFermeture) {
                reponse = await this.aiteRequeteRapport(
                    this.aiteCodeVisite || false,
                    enAttente,
                    true
                );
                if (reponse?.code_requis) {
                    reponse = null;
                    parCode = true;
                }
            }
            if (!parCode) {
                // Le rapport est là, ou le refus a été affiché.
            } else if (
                !depuisFermeture &&
                this.cashier &&
                this.aiteCodeVisite &&
                this.aitePeut("rapport_fermeture")
            ) {
                reponse = await this.aiteRequeteRapport(this.aiteCodeVisite, enAttente);
            } else if (
                !(await this.aiteIdentifier({ titre: TITRES.rapportFermeture, verifier: demander }))
            ) {
                return;
            }
            if (reponse?.html) {
                await makeAwaitable(this.dialog, AiteRapportFermeturePopup, {
                    html: reponse.html,
                    session: reponse.session || "",
                });
            }
        } finally {
            this.aiteGestesEnCours--;
            this.aiteFinDeGeste();
        }
    },

    /** Envoie les additions en attente de la tablette ; rend le nombre de
     * celles qui restent à envoyer (réseau perdu entre-temps). */
    async aiteAdditionsEnAttente() {
        try {
            await this.syncAllOrders();
        } catch {
            // Rien : le rapport dit combien d'additions restent sur la tablette.
        }
        try {
            const { orderToCreate = [], orderToUpdate = [] } = this.getPendingOrder() || {};
            return new Set([...orderToCreate, ...orderToUpdate].map((o) => o.uuid)).size;
        } catch {
            return 0;
        }
    },

    /** La requête du rapport : rend `{html, session}`, ou faux après avoir
     * affiché le refus du serveur, ou l'absence de réseau. Avec
     * `codeDemandable`, une demande de code du serveur est rendue telle
     * quelle (`{code_requis}`), sans message. */
    async aiteRequeteRapport(code, enAttente = 0, codeDemandable = false) {
        let reponse;
        try {
            reponse = await this.data.call("pos.session", "aite_rapport_fermeture", [
                [this.session.id],
                code || false,
                enAttente || 0,
            ]);
        } catch (erreur) {
            if (erreur instanceof ConnectionLostError) {
                this.notification.add(MESSAGES.rapportHorsLigne, { type: "danger" });
                return false;
            }
            if (erreur instanceof RPCError && erreur.data?.message) {
                this.notification.add(erreur.data.message, { type: "danger" });
                return false;
            }
            throw erreur;
        }
        if (reponse?.code_requis && codeDemandable) {
            return { code_requis: true };
        }
        if (reponse?.erreur) {
            this.notification.add(reponse.erreur, { type: "danger" });
            return false;
        }
        return reponse;
    },

    /** Entrée ou sortie d'espèces : code si personne n'est identifié ; sans
     * le droit, R15 (le serveur vérifie aussi, `try_cash_in_out`). */
    async cashMove() {
        if (!this.aiteActif) {
            return super.cashMove(...arguments);
        }
        return this.aiteGeste({
            titre: TITRES.especes,
            geste: "especes",
            refus: MESSAGES.R15,
            action: () => super.cashMove(...arguments),
        });
    },

    /** « J'encaisse » : une personne qui n'encaisse pas fait taper le code
     * de la caissière, dans la même fenêtre ; un autre code de serveur est
     * refusé (R10) et la fenêtre attend. La caissière reste identifiée
     * jusqu'au verrou (« encaissée par » = elle). */
    async pay() {
        if (!this.aiteActif || this.aitePeut("encaisser")) {
            return super.pay(...arguments);
        }
        const nom = this.cashier?.name;
        const employe = await this.aiteIdentifier({
            titre: TITRES.encaisser,
            sousTitre: nom ? TEXTES.neSaitPasEncaisser(nom) : "",
            verifier: (personne) => {
                if (this.aiteEmployePeut(personne, "encaisser")) {
                    return true;
                }
                this.notification.add(MESSAGES.R10, { type: "danger" });
                return false;
            },
        });
        if (!employe) {
            return;
        }
        return super.pay(...arguments);
    },

    /** Toucher une table depuis le plan demande toujours le code (T1), sauf
     * la table d'arrivée d'un « Déplacer ou réunir » et, réglage « Garder
     * l'employé identifié » au-delà de 0, quand un employé est gardé sur le
     * plan : il continue comme depuis l'écran de commande (nombre de
     * personnes seul, choix du groupe, sans code ; `showScreen` contrôle la
     * table d'un collègue). Avant l'ouverture de
     * la caisse : R3, après avoir relu l'état sur le serveur. Depuis l'écran
     * de commande (sélecteur « Table »), la personne identifiée continue,
     * après avoir enregistré l'addition qu'elle quitte ; `showScreen`
     * contrôle la table d'un collègue.
     *
     * Une table libre (incrément 3) : l'état des tables est relu sur le
     * serveur (un autre poste a pu l'ouvrir), puis le nombre de personnes est
     * demandé — dans la fenêtre du code depuis le plan, seul depuis l'écran
     * de commande ; « Retour » n'ouvre rien. L'addition est alors posée à ce
     * nombre, « ouverte par » la personne identifiée, réservée (occupée sur
     * tous les postes, même sans produit) et enregistrée aussitôt : le
     * serveur pose l'heure d'ouverture. Dans une salle qui ne demande pas le
     * nombre de personnes, rien n'est demandé après le code (ni seul depuis
     * l'écran de commande) : la même relecture, puis l'addition est posée à
     * `PERSONNES_SANS_QUESTION`.
     *
     * Une table qui a deux groupes ou plus (« 12 », « 12B ») : la fenêtre
     * « Table 12 — quel groupe ? » vient après le code et AVANT que la
     * personne soit identifiée (« Retour » : personne n'est identifié) ;
     * depuis l'écran de commande, la même fenêtre, sans code. Le groupe
     * retenu, s'il n'est pas l'addition de la table, s'ouvre comme un onglet
     * (`aiteOuvrirGroupe`), sans passer par Odoo, qui poserait une addition
     * neuve sur la table. Rien de cela pendant la suite d'un déplacement. */
    async setTableFromUi(table, orderUuid = null) {
        if (!this.aiteActif) {
            return super.setTableFromUi(...arguments);
        }
        if (this.session.state === "opening_control") {
            if (this.aiteRelectureEnCours) {
                return; // second toucher pendant la relecture
            }
            this.aiteRelectureEnCours = true;
            try {
                if (!(await this.aiteCaisseOuverte())) {
                    this.notification.add(MESSAGES.R3, { type: "danger" });
                    return;
                }
            } finally {
                this.aiteRelectureEnCours = false;
            }
        }
        if (this.aiteRetourApresTransfert) {
            return this.aiteRevenirApresTransfert();
        }
        const tete = table.parent_id ? table.getParent() : table;
        let personnes = 0;
        let groupe = null; // le groupe retenu, s'il y en a plusieurs à la table
        const surLePlan = this.mainScreen.component?.name === "FloorScreen";
        const sansCode =
            surLePlan &&
            !this.aiteSuiteTransfert &&
            !codeAuToucher(this.config.aite_delai_identification, this.cashier);
        if (surLePlan && !sansCode) {
            if (this.aiteSuiteTransfert) {
                this.aiteSuiteTransfert = false;
            } else {
                if (this.aiteIdentificationEnCours) {
                    return; // second toucher pendant que la fenêtre est ouverte
                }
                this.aiteVerrouiller();
                const resultat = await this.aiteDemanderCode({
                    titre: TITRES.table(tete.table_number),
                    personnes: () => this.aiteEtapePersonnes(tete),
                });
                if (!resultat) {
                    return;
                }
                personnes = resultat.personnes;
                if (!personnes) {
                    groupe = await this.aiteGroupeAOuvrir(tete, resultat.employe);
                    if (groupe === false) {
                        return; // « Retour » : personne n'est identifié
                    }
                }
                await this.aiteDevenir(resultat.employe, resultat.code);
            }
        } else {
            if (this.aiteIdentificationEnCours) {
                return;
            }
            await this.aiteQuitterAddition();
            const etape = await this.aiteEtapePersonnes(tete);
            if (etape) {
                personnes = await this.aitePersonnesDeLEtape(etape);
                if (!personnes) {
                    return; // « Retour » : on reste sur l'addition en cours
                }
            } else {
                groupe = await this.aiteGroupeAOuvrir(tete, this.cashier);
                if (groupe === false) {
                    return; // « Retour » : on reste sur l'addition en cours
                }
            }
        }
        if (groupe && !groupe.table_id && !groupe.finalized) {
            return this.aiteOuvrirGroupe(groupe);
        }
        const resultat = await super.setTableFromUi(...arguments);
        if (personnes) {
            await this.aiteOuvrirLAddition(this.get_order(), personnes, tete);
        }
        return resultat;
    },

    /** Vrai si la table (ou sa table parente) n'a aucune addition ouverte sur
     * ce poste, ni aucun groupe (« 12B » resté seul après le paiement de
     * « 12 » : la table est encore occupée, on ne redemande pas le nombre de
     * personnes). */
    aiteTableLibre(tete) {
        if (this.aiteGroupesDeLaTable(tete).some((o) => !o.table_id)) {
            return false;
        }
        // Libre seulement si le plan la montre libre aussi : sur une version
        // plus ancienne d'Odoo 18, la table peut être verte sur le plan sans
        // que la liste des additions du poste la contienne encore (constat du
        // client : la table ouverte redemandait le nombre de personnes).
        if (this.tableHasOrders?.(tete)) {
            return false;
        }
        const commandes = this.getActiveOrdersOnTable
            ? this.getActiveOrdersOnTable(tete)
            : this.models["pos.order"].filter((o) => o.table_id?.id === tete.id && !o.finalized);
        return !commandes.length;
    },

    /** Avant l'étape « personnes » : la table semble libre ? L'état des
     * tables est relu sur le serveur (Odoo ne l'attend pas), et l'étape n'a
     * lieu que si elle l'est toujours, hors déplacement. Rend le titre de
     * l'étape, ou faux. Si la relecture échoue (hors connexion), l'état
     * connu du poste fait foi. Une table libre d'une salle qui ne demande pas
     * le nombre de personnes : rend ce nombre d'office
     * (`PERSONNES_SANS_QUESTION`), que la fenêtre du code reprend sans ouvrir
     * l'étape. */
    async aiteEtapePersonnes(tete) {
        if (this.isOrderTransferMode || !this.aiteTableLibre(tete)) {
            return false;
        }
        try {
            // `deviceSync` n'existe que dans les versions récentes d'Odoo 18 :
            // sinon, les additions de la table sont relues autrement.
            if (this.deviceSync?.readDataFromServer) {
                await this.deviceSync.readDataFromServer();
            } else {
                await this.syncAllOrders({ table_ids: [tete.id] });
            }
        } catch {
            // hors connexion : l'état connu du poste fait foi
        }
        if (!this.aiteTableLibre(tete)) {
            return false;
        }
        return etapeDeLaTable(tete, TITRES.personnes(tete.table_number));
    },

    /** Une addition qui s'ouvre (table libre, numéro tapé, part portée sur une
     * table libre) : son nombre de personnes, « ouverte par » la personne
     * identifiée, réservée, puis enregistrée aussitôt. */
    async aiteOuvrirLAddition(order, personnes, tete = null) {
        if (!order || order.finalized || (tete && order.table_id?.id !== tete.id)) {
            return;
        }
        order.setCustomerCount(personnes);
        if (!order.aite_ouverte_par_id) {
            order.update({ aite_ouverte_par_id: this.cashier });
        }
        order.setBooked(true);
        await this.aiteSynchroniser(order);
    },

    /** Odoo reprend, pour une table touchée, une addition sans table et sans
     * produit : en mode, seulement une addition résiduelle (jamais
     * enregistrée, jamais réservée, sans nom), pas un numéro tapé, une vente
     * sans table ni une part encore vides. Sinon une addition neuve est
     * posée sur la table, et Odoo la retrouve. */
    async setTable(table, orderUuid = null) {
        if (
            this.aiteActif &&
            table &&
            !table.orders.some((o) => o.uuid === orderUuid || !o.finalized)
        ) {
            const residuelle = this.models["pos.order"].find(
                (o) =>
                    !o.table_id &&
                    !o.finalized &&
                    o.lines.length === 0 &&
                    !o.isBooked &&
                    !o.floating_order_name &&
                    !o.aite_ouverte_par_id
            );
            if (residuelle) {
                residuelle.update({ table_id: table });
            } else {
                this.selectedTable = table;
                this.add_new_order();
            }
        }
        return super.setTable(...arguments);
    },

    /** Les additions ouvertes de la table, même encore sans produit : une
     * table ouverte (personnes saisies, `aiteOuvrirLAddition`) en est une.
     * C'est la règle d'Odoo 18 depuis le 24/02/2026 (commit d9dfd8dcf,
     * « transfer to booked table ») ; avant, seules comptaient les additions
     * avec des lignes, et « Déplacer ou réunir » vers une table ouverte mais
     * vide échouait (« destinationOrder is undefined ») ou supprimait
     * l'addition déplacée. */
    getActiveOrdersOnTable(table) {
        if (!this.aiteActif) {
            return super.getActiveOrdersOnTable(...arguments);
        }
        return this.models["pos.order"].filter((o) => o.table_id?.id === table.id && !o.finalized);
    },

    /** « Déplacer ou réunir » : la table d'arrivée s'ouvre sans code (la
     * même personne continue). Un déplacement abandonné au retour au plan
     * sans activité ne transfère rien : Odoo laisse son écouteur de clic en
     * place, et la table touchée ensuite sur le plan verrouillé recevrait
     * l'addition. Le drapeau d'abandon ne vaut que pour ce premier toucher :
     * il est retombé si ce toucher n'est pas une table, et à chaque nouveau
     * déplacement (control_buttons.js).
     *
     * Incrément 3 :
     * - la table d'un collègue (R19) : rien n'est réuni, retour à l'addition ;
     * - ce qui a été saisi est d'abord enregistré (journal des saisies), puis
     *   le déplacement est signalé au serveur : ni saisie, ni retrait ;
     * - table d'arrivée occupée : les personnes s'additionnent et l'heure
     *   d'ouverture la plus ancienne est gardée (Q29) ;
     * - une addition sans table et sans personne (part « 12B », vente sans
     *   table) portée sur une table libre : l'étape personnes seule ;
     *   « Retour » : rien n'est déplacé ; sur une table libre d'une salle qui
     *   ne demande pas le nombre de personnes, aucune étape : la part y est
     *   posée à `PERSONNES_SANS_QUESTION`.
     *
     * Les groupes : chaque groupe bouge seul. « 12B » vers la table 12 qui a
     * son addition : versé dans « 12 » (le chemin de toute réunion). « 12B »
     * vers la table 12 qui n'a plus d'addition à elle : R33, rien ne bouge.
     * « 12B » vers une table libre : l'étape personnes, il devient l'addition
     * de cette table. */
    async transferOrder(orderUuid, destinationTable) {
        if (!this.aiteActif) {
            return super.transferOrder(...arguments);
        }
        if (this.aiteTransfertAbandonne) {
            // Odoo appelle ensuite setTableFromUi : la fenêtre du code ouverte
            // par le toucher de la table le tient (un seul code demandé).
            this.aiteTransfertAbandonne = false;
            return;
        }
        const order = this.models["pos.order"].getBy("uuid", orderUuid);
        const destination = this.getActiveOrdersOnTable(destinationTable)[0];
        const reunion = Boolean(destination && order && destination !== order);
        const collegue = reunion ? destination.aite_ouverte_par_id : null;
        if (collegue && collegue.id !== this.cashier?.id && !this.aitePeut("table_collegue")) {
            this.notification.add(MESSAGES.R19(destinationTable.table_number, collegue.name), {
                type: "danger",
            });
            this.aiteRetourApresTransfert = orderUuid;
            return;
        }
        // Un groupe (« 12B ») porté sur SA table, qui n'a plus d'addition à
        // elle : il y est déjà. Rien ne bouge (R33), retour au groupe.
        const teteArrivee = destinationTable.parent_id
            ? destinationTable.getParent()
            : destinationTable;
        if (
            !destination &&
            this.aiteEstUnGroupe(order) &&
            order.aite_table_groupe_id.id === teteArrivee.id
        ) {
            this.notification.add(MESSAGES.R33(teteArrivee.table_number), { type: "danger" });
            this.aiteRetourApresTransfert = orderUuid;
            return;
        }
        let personnes = 0;
        if (order && !destination && !order.table_id && !(order.customer_count >= 1)) {
            // Une salle qui ne demande pas le nombre de personnes : la part
            // y est posée d'office, sans fenêtre.
            personnes = this.aiteDemandePersonnes(destinationTable)
                ? await this.aiteDemanderPersonnes(TITRES.personnes(destinationTable.table_number))
                : PERSONNES_SANS_QUESTION;
            if (!personnes) {
                this.aiteRetourApresTransfert = orderUuid;
                return;
            }
        }
        await this.aiteQuitterAddition(order);
        const personnesSource = order?.customer_count || 0;
        const heureSource = order?.aite_heure_ouverture;
        const numeroSource = order?.aite_numero_envoi || 0;
        if (personnes) {
            // Avant Odoo, qui enregistre l'addition sur sa nouvelle table : le
            // serveur ne la reçoit jamais à table avec 0 personne.
            order.setCustomerCount(personnes);
        }
        this.aiteDeplacementEnCours = true;
        try {
            await super.transferOrder(...arguments);
            if (reunion) {
                destination.setCustomerCount((destination.customer_count || 0) + personnesSource);
                if (
                    heureSource &&
                    (!destination.aite_heure_ouverture ||
                        heureSource < destination.aite_heure_ouverture)
                ) {
                    destination.update({ aite_heure_ouverture: heureSource });
                }
                // Une couleur par envoi : l'addition d'arrivée garde le plus
                // grand des deux numéros d'envoi.
                if (numeroSource > (destination.aite_numero_envoi || 0)) {
                    destination.update({ aite_numero_envoi: numeroSource });
                }
                this.aiteMarquerLesProduitsVerses(destination);
                await this.aiteSynchroniser(destination, { deplacement: true });
            }
        } finally {
            this.aiteDeplacementEnCours = false;
        }
        this.aiteSuiteTransfert = true;
    },

    /** Après une réunion : chaque produit déjà envoyé porte la marque de SA
     * ligne dans l'addition d'arrivée. L'Odoo 18 publié avant l'été 2025
     * laissait sur le produit versé la marque de la ligne de départ, qui
     * n'existe plus : « J'envoie » le croyait retiré (un bon « annulé »), puis
     * ajouté (un second bon du même produit). Sur un Odoo plus récent, la
     * marque est déjà la bonne : rien n'est changé. */
    aiteMarquerLesProduitsVerses(order) {
        const envoyes = order.last_order_preparation_change?.lines || {};
        for (const ligne of order.lines) {
            const envoye = envoyes[ligne.preparationKey];
            if (envoye && envoye.uuid !== ligne.uuid) {
                envoye.uuid = ligne.uuid;
            }
        }
    },

    /** Après un déplacement refusé (R19) ou abandonné (« Retour » à l'étape
     * personnes), Odoo touche la table d'arrivée : on revient à l'addition
     * de départ, avec la même personne. */
    aiteRevenirApresTransfert() {
        const uuid = this.aiteRetourApresTransfert;
        this.aiteRetourApresTransfert = null;
        const order = this.models["pos.order"].getBy("uuid", uuid);
        if (!order || order.finalized || !this.cashier) {
            return this.showScreen("FloorScreen");
        }
        this.selectedTable = order.table_id || null;
        this.set_order(order);
        return this.showScreen("ProductScreen");
    },

    // ------------------------------------------------------------------
    // Plusieurs groupes sur une même table
    // ------------------------------------------------------------------

    /** La règle unique : un groupe (« 12B ») est une addition sans table qui
     * garde sa table dans `aite_table_groupe_id`. Porté sur une table, ce
     * n'est plus un groupe : c'est l'addition de cette table. */
    aiteEstUnGroupe(order) {
        return Boolean(order && order.aite_table_groupe_id && !order.table_id);
    },

    /** La table d'une addition : la sienne, sinon celle de son groupe ; rien
     * pour une part divisée, un numéro tapé ou une vente sans table. */
    aiteTableDe(order) {
        if (order?.table_id) {
            return order.table_id;
        }
        return this.aiteEstUnGroupe(order) ? order.aite_table_groupe_id : null;
    },

    /** Les groupes ouverts d'une table (ou de sa table parente) : l'addition
     * qui porte la table, puis les groupes liés à cette table, dans l'ordre
     * du numéro du serveur (un groupe pas encore enregistré vient après). Un
     * groupe vide jamais enregistré ne compte pas : il disparaît seul. Une
     * part née de « Diviser l'addition » n'est pas un groupe. */
    aiteGroupesDeLaTable(table) {
        const tete = table?.parent_id ? table.getParent() : table;
        if (!tete) {
            return [];
        }
        // Une seule passe sur les additions en mémoire, puis le tri des
        // seules additions de la table : le plan appelle ceci pour chaque
        // table à chaque rendu (couleur, durée, groupes), et les additions
        // payées restent en mémoire pendant le service.
        const rang = (o) => (typeof o.id === "number" ? o.id : Infinity);
        const siennes = [];
        const groupes = [];
        this.models["pos.order"].forEach((o) => {
            if (o.finalized) {
                return;
            }
            if (o.table_id) {
                if (o.table_id.id === tete.id) {
                    siennes.push(o);
                }
            } else if (
                this.aiteEstUnGroupe(o) &&
                o.aite_table_groupe_id.id === tete.id &&
                (typeof o.id === "number" || o.lines.length > 0)
            ) {
                groupes.push(o);
            }
        });
        const parRang = (a, b) => rang(a) - rang(b);
        return [...siennes.sort(parRang), ...groupes.sort(parRang)];
    },

    /** Occupée sur le plan : la table a son addition (la règle d'Odoo), ou
     * un groupe encore ouvert (« 12 » payée, « 12B » pas encore). */
    aiteTableOccupee(table) {
        return (
            Boolean(this.tableHasOrders(table)) ||
            this.aiteGroupesDeLaTable(table).some((o) => !o.table_id)
        );
    },

    /** Minutes depuis l'ouverture du groupe ouvert le plus ancien de la
     * table (chaque groupe a sa propre heure), ou `null` : table libre, ou
     * aucun groupe encore enregistré. */
    aiteMinutesDeLaTable(table) {
        let minutes = null;
        for (const order of this.aiteGroupesDeLaTable(table)) {
            const siennes = this.aiteMinutesOuverte(order);
            if (siennes !== null && (minutes === null || siennes > minutes)) {
                minutes = siennes;
            }
        }
        return minutes;
    },

    /** Le numéro du dernier envoi de la table (une couleur par envoi) : le
     * plus grand de ses additions ouvertes, la table et ses groupes ; 0 si
     * rien n'est parti. */
    aiteNumeroEnvoiDeLaTable(table) {
        return numeroDeLaTable(
            this.aiteGroupesDeLaTable(table).map((order) => order.aite_numero_envoi)
        );
    },

    /** Vrai si le plan donne une couleur par envoi (réglage de la caisse). */
    get aiteCouleurParEnvoi() {
        return Boolean(this.aiteActif && this.config.aite_couleur_par_envoi);
    },

    /** Ce qu'un bouton de la fenêtre de choix dit d'un groupe : son nom, ses
     * articles et son montant, ses deux premiers produits. */
    aiteResumeDuGroupe(order) {
        const lignes = order.lines.filter((line) => line.qty > 0);
        const articles = lignes.reduce((somme, line) => somme + line.qty, 0);
        const noms = [];
        for (const line of lignes) {
            const nom = line.product_id?.display_name || line.full_product_name || "";
            if (nom && !noms.includes(nom)) {
                noms.push(nom);
            }
        }
        return {
            uuid: order.uuid,
            nom: String(this.aiteNomAddition(order)),
            detail: TEXTES.groupeDetail(
                articles,
                this.env.utils.formatCurrency(order.get_total_with_tax())
            ),
            produits: TEXTES.groupeProduits(noms),
        };
    },

    /** La fenêtre « Table 12 — quel groupe ? » : rend l'addition touchée, ou
     * faux (« Retour »). Une seule fenêtre à la fois, comme celle du code. */
    async aiteChoisirGroupe(table, groupes) {
        if (this.aiteIdentificationEnCours) {
            return false;
        }
        this.aiteIdentificationEnCours = true;
        try {
            const uuid = await makeAwaitable(this.dialog, AiteGroupesPopup, {
                titre: TITRES.quelGroupe(table.table_number),
                groupes: groupes.map((order) => this.aiteResumeDuGroupe(order)),
            });
            const choisi = uuid && groupes.find((order) => order.uuid === uuid);
            return choisi && !choisi.finalized ? choisi : false;
        } finally {
            this.aiteIdentificationEnCours = false;
        }
    },

    /** Pour une table touchée qui est déjà ouverte : quel groupe ouvrir pour
     * `employe` ? Rend `null` (aucun groupe : le chemin d'avant), l'addition
     * à ouvrir, ou faux (« Retour » dans la fenêtre de choix).
     * - un seul groupe : lui, sans fenêtre (même si c'est « 12B » resté
     *   seul) ;
     * - deux ou plus : la fenêtre de choix, sauf si `employe` n'a accès à
     *   aucun (la table d'un collègue) : le premier est rendu, et le point de
     *   passage `showScreen` répond R4, sans fenêtre. */
    async aiteGroupeAOuvrir(tete, employe) {
        const groupes = this.aiteGroupesDeLaTable(tete);
        if (groupes.length <= 1) {
            return groupes[0] || null;
        }
        const partout = this.aiteEmployePeut(employe, "table_collegue");
        const accessible = (order) =>
            partout ||
            !order.aite_ouverte_par_id ||
            order.aite_ouverte_par_id.id === employe?.id;
        if (!groupes.some(accessible)) {
            return groupes[0];
        }
        return this.aiteChoisirGroupe(tete, groupes);
    },

    /** Ouvre un groupe sans table, comme le toucher de son onglet
     * (`OrderTabs.selectFloatingOrder` d'Odoo) : aucune table choisie,
     * l'addition courante, puis son écran mémorisé par le point de passage
     * `showScreen` (table d'un collègue : R4). */
    aiteOuvrirGroupe(order) {
        this.selectedTable = null;
        this.set_order(order);
        const ecran = order.get_screen_data()?.name || "ProductScreen";
        return this.showScreen(
            ecran,
            ecran === "PaymentScreen" ? { orderUuid: order.uuid } : {}
        );
    },

    /** Vrai si « Nouveau groupe à cette table » est proposé pour l'addition
     * affichée : la case de la caisse est cochée, et l'addition porte une
     * table ou est un groupe (pas une part divisée, un numéro tapé ni une
     * vente sans table). */
    aitePeutOuvrirUnGroupe(order = this.get_order()) {
        return Boolean(
            this.aiteActif && this.config.aite_groupes_table && this.aiteTableDe(order)
        );
    },

    /** « Actions » → « Nouveau groupe à cette table » : une addition sans
     * table, nommée « 12B » (puis « 12C », « 12D »), liée à la table de
     * l'addition affichée. Aucune question : l'écran de commande vide du
     * groupe, 0 personne, « ouverte par » le serveur de la table.
     *
     * - Avant : ce qui a été saisi sur l'addition quittée est enregistré,
     *   puis le serveur est relu (un autre poste a pu ouvrir un groupe) ;
     *   hors connexion, on continue avec ce que le poste connaît.
     * - Quatre groupes au plus par table (R32).
     * - Un groupe vide, jamais enregistré, resté sur ce poste pour cette
     *   table est repris au lieu d'en créer un autre.
     * - Le groupe n'est ni réservé ni enregistré : il n'existe sur le
     *   serveur qu'à son premier envoi (« J'envoie », ou l'écran quitté avec
     *   un produit saisi), et disparaît seul au retour au plan s'il est
     *   resté vide. Jusque-là, un autre poste ne le connaît pas : s'il ouvre
     *   lui aussi un groupe à cette table, il le nomme « 12B » de son côté.
     * - `selectedTable` est vidé AVANT `add_new_order` : sinon Odoo poserait
     *   la table sur l'addition neuve, et la confondrait avec « 12 ». */
    async aiteNouveauGroupe() {
        const affichee = this.get_order();
        const table = this.aiteTableDe(affichee);
        if (!this.aitePeutOuvrirUnGroupe(affichee) || this.aiteGroupeEnCreation) {
            return;
        }
        const tete = table.parent_id ? table.getParent() : table;
        this.aiteGroupeEnCreation = true; // second toucher pendant la relecture
        try {
            await this.aiteQuitterAddition(affichee);
            try {
                if (this.deviceSync?.readDataFromServer) {
                    await this.deviceSync.readDataFromServer();
                } else {
                    await this.syncAllOrders({ table_ids: [tete.id] });
                }
            } catch {
                // hors connexion : l'état connu du poste fait foi
            }
            if (this.get_order() !== affichee || !this.cashier) {
                return; // l'écran a changé pendant la relecture
            }
            const numero = String(tete.table_number);
            const vide = this.models["pos.order"].find(
                (o) =>
                    !o.finalized &&
                    this.aiteEstUnGroupe(o) &&
                    o.aite_table_groupe_id.id === tete.id &&
                    typeof o.id !== "number" &&
                    o.lines.length === 0
            );
            if (this.aiteGroupesDeLaTable(tete).length >= GROUPES_MAXIMUM) {
                this.notification.add(MESSAGES.R32(numero), { type: "danger" });
                return;
            }
            const nomsOuverts = this.models["pos.order"]
                .filter((o) => !o.finalized && o !== vide)
                .map((o) => String(this.aiteNomAddition(o)));
            const nom = nomDuGroupeSuivant(numero, nomsOuverts);
            if (!nom) {
                // Toutes les lettres jusqu'à « Z » sont prises par des parts
                // divisées encore ouvertes : pas de nom pour un groupe de plus.
                this.notification.add(MESSAGES.R32(numero), { type: "danger" });
                return;
            }
            this.selectedTable = null;
            const groupe = vide || this.add_new_order();
            if (vide) {
                this.set_order(vide);
            }
            groupe.floating_order_name = nom;
            groupe.update({
                aite_table_groupe_id: tete,
                aite_origine_uuid: affichee.uuid,
                aite_groupe_uuid: groupe.uuid,
                aite_ouverte_par_id: affichee.aite_ouverte_par_id || this.cashier,
            });
            groupe.setCustomerCount(0);
            this.notification.add(TEXTES.groupeOuvert(nom), { type: "success" });
            return this.showScreen("ProductScreen");
        } finally {
            this.aiteGroupeEnCreation = false;
        }
    },

    /** Au retour au plan : un groupe vide, jamais enregistré, qui n'est pas
     * l'addition affichée (celle-là, Odoo la retire lui-même) ne reste pas
     * dans les onglets du poste. */
    aiteOublierGroupesVides() {
        const courante = this.get_order();
        const vides = this.models["pos.order"].filter(
            (o) =>
                o !== courante &&
                !o.finalized &&
                this.aiteEstUnGroupe(o) &&
                typeof o.id !== "number" &&
                o.lines.length === 0
        );
        for (const order of vides) {
            this.removeOrder(order, false);
        }
    },

    /** Le ticket d'un groupe dit à quel groupe il est : « Table 12B » (une
     * facture séparée). Odoo ne met la table en tête que pour une addition
     * qui en porte une ; le gabarit du ticket lit `table` dans les deux
     * versions d'Odoo 18. */
    getReceiptHeaderData(order) {
        const json = super.getReceiptHeaderData(...arguments);
        if (this.aiteActif && this.aiteEstUnGroupe(order) && order.floating_order_name) {
            json.table = order.floating_order_name;
        }
        // Une table d'une salle qui ne demande pas le nombre de personnes (au
        // Messager, « À emporter ») : l'en-tête d'Odoo n'imprime pas
        // « Invités : 1 » (il se tait à 0 ; le nombre enregistré ne change pas).
        if (this.aiteActif && order?.table_id && "customer_count" in json) {
            json.customer_count = personnesDuTicket(order.table_id, json.customer_count);
        }
        return json;
    },

    // ------------------------------------------------------------------
    // Numéro qui n'est pas sur le plan, vente sans table (incrément 3)
    // ------------------------------------------------------------------

    /** Un numéro tapé qui n'est pas sur le plan ouvre une table à ce nom
     * (Q25, T11) : avant l'ouverture de la caisse, R3 ; sur le plan
     * verrouillé, le code puis le nombre de personnes, dans la même fenêtre ;
     * depuis l'écran de commande, le nombre seul. « Retour » : l'addition
     * neuve est retirée ; depuis l'écran de commande, la même personne
     * revient à l'addition d'avant (`precedente`, celle qui était affichée
     * quand « Table » a été touché), comme pour une table libre du
     * sélecteur ; depuis le plan, le plan reste verrouillé. Puis `ouvrir()`
     * (l'écran de commande d'Odoo). */
    async aiteOuvrirNumero(order, ouvrir, precedente = null) {
        const numero = order.floating_order_name;
        const abandonner = () => {
            this.removeOrder(order, false);
            const avant = precedente && this.models["pos.order"].getBy("uuid", precedente.uuid);
            if (this.cashier && avant && !avant.finalized) {
                this.selectedTable = avant.table_id || null;
                this.set_order(avant);
                return this.showScreen("ProductScreen");
            }
            this.showScreen("FloorScreen");
        };
        if (!(await this.aiteCaisseOuverte())) {
            this.notification.add(MESSAGES.R3, { type: "danger" });
            return abandonner();
        }
        let personnes;
        if (!this.cashier) {
            const resultat = await this.aiteDemanderCode({
                titre: TITRES.table(numero),
                personnes: async () => TITRES.personnes(numero),
            });
            if (!resultat) {
                return abandonner();
            }
            await this.aiteDevenir(resultat.employe, resultat.code);
            personnes = resultat.personnes;
        } else {
            personnes = await this.aiteDemanderPersonnes(TITRES.personnes(numero));
        }
        if (!personnes) {
            return abandonner();
        }
        await this.aiteOuvrirLAddition(order, personnes);
        return ouvrir();
    },

    /** Le « + » (case « Autoriser la vente sans table » cochée) : le code si
     * personne n'est identifié ; il faut le droit « vente_sans_table »
     * (caissière et au-dessus), sinon R17. La vente compte 0 personne (Q76). */
    aiteVenteSansTable(ouvrir) {
        return this.aiteGeste({
            titre: TITRES.prendreLaMain,
            geste: "vente_sans_table",
            refus: MESSAGES.R17,
            action: () => {
                // pos_restaurant ne rend pas l'addition créée : c'est la courante.
                const order = ouvrir() || this.get_order();
                if (order) {
                    order.setCustomerCount(0);
                    order.update({ aite_ouverte_par_id: this.cashier });
                }
                return order;
            },
        });
    },

    // ------------------------------------------------------------------
    // L'écran de commande : phrase d'état
    // ------------------------------------------------------------------

    /** Minutes écoulées depuis l'heure d'ouverture posée par le serveur, ou
     * `null` (pas encore enregistrée). */
    aiteMinutesOuverte(order) {
        const heure = order?.aite_heure_ouverture;
        if (!heure) {
            return null;
        }
        const debut = typeof heure === "string" ? deserializeDateTime(heure) : heure;
        if (!debut?.isValid) {
            return null;
        }
        return Math.max(0, Math.floor(luxon.DateTime.now().diff(debut, "minutes").minutes));
    },

    /** « Table 12 · ouverte par Awa · 35 min ». Lire `aiteHorloge` abonne
     * l'écran de commande au tic de sa minuterie : la durée suit, sans que
     * personne ne touche l'écran (partie 1.3 ; revue de l'incrément 5). */
    aiteEtatCommande(order) {
        void this.aiteHorloge; // abonnement au tic de la minuterie
        if (!order) {
            return "";
        }
        const nom = order.table_id?.table_number ?? order.floating_order_name;
        const parties = [nom ? TEXTES.table(nom) : TEXTES.venteSansTable];
        if (order.aite_ouverte_par_id?.name) {
            parties.push(TEXTES.ouvertePar(order.aite_ouverte_par_id.name));
        }
        const minutes = this.aiteMinutesOuverte(order);
        if (minutes !== null) {
            parties.push(TEXTES.duree(minutes));
        }
        return parties.join(" · ");
    },

    // ------------------------------------------------------------------
    // Incrément 4 : ce qui est parti, et son annulation
    // ------------------------------------------------------------------

    /** Tout produit compte comme « à envoyer », même d'une famille sans
     * imprimante (REST-10 critère 4) : sinon il ne serait jamais « parti »,
     * donc jamais verrouillé. L'impression reste filtrée imprimante par
     * imprimante (sendOrderInPreparation ne passe pas par ici). */
    getOrderChanges(skipped = false, order = this.get_order()) {
        if (!this.aiteActif) {
            return super.getOrderChanges(...arguments);
        }
        return getOrderChanges(order, skipped, new Set());
    },

    /** Les lignes de l'addition dont une part est partie en cuisine ou au bar. */
    aiteLignesEnvoyees(order) {
        return (order?.lines || []).filter((line) => partEnvoyee(line) > 0);
    },

    aitePorteDesEnvois(order) {
        return this.aiteLignesEnvoyees(order).length > 0;
    },

    /** R4 si l'addition est celle d'un collègue (Q19), sinon rien. */
    aiteRefusTableDUnCollegue(order) {
        const ouvertePar = order?.aite_ouverte_par_id;
        if (
            !ouvertePar ||
            !this.cashier ||
            ouvertePar.id === this.cashier.id ||
            this.aitePeut("table_collegue")
        ) {
            return null;
        }
        return this.aiteEstVenteSansTable(order)
            ? MESSAGES.R4vente(order.getFloatingOrderName(), ouvertePar.name)
            : MESSAGES.R4(this.aiteNomAddition(order), ouvertePar.name);
    },

    /** Les motifs actifs, lus sur le serveur à l'ouverture de la fenêtre
     * (REST-12 critère 5). Hors connexion : R27, et rien. */
    async aiteMotifs() {
        try {
            return await this.data.call("pos.session", "aite_motifs_annulation", [
                [this.session.id],
            ]);
        } catch (erreur) {
            if (erreur instanceof ConnectionLostError) {
                this.notification.add(MESSAGES.R27(TEXTES.annuler), { type: "danger" });
                return null;
            }
            throw erreur;
        }
    },

    /** La requête de la fenêtre d'annulation (`aite_autoriser_annulation`).
     * Rend la réponse du serveur, `"fermer"` (refus : la fenêtre se ferme) ou
     * `false` (pas de réseau, R27 : la fenêtre reste, la clé est gardée). */
    async aiteDemanderAnnulation({ orderIds, lignes, code, motif_id, commentaire, demande, nature }) {
        this.aiteAnnulationEnvoi = true;
        let reponse;
        try {
            reponse = await this.data.call("pos.order", "aite_autoriser_annulation", [
                orderIds,
                lignes,
                code,
                motif_id,
                commentaire || false,
                this.cashier?.id || false,
                demande,
                nature,
            ]);
        } catch (erreur) {
            if (erreur instanceof ConnectionLostError) {
                this.notification.add(MESSAGES.R27(TEXTES.annuler), { type: "danger" });
                return false;
            }
            if (erreur instanceof RPCError && erreur.data?.message) {
                this.notification.add(erreur.data.message, { type: "danger" });
                return "fermer";
            }
            throw erreur;
        } finally {
            this.aiteAnnulationEnvoi = false;
        }
        if (reponse?.erreur) {
            this.notification.add(reponse.erreur, { type: "danger" });
            return "fermer";
        }
        return reponse;
    },

    /** La fenêtre d'annulation, pour un produit, une table ou les tables à
     * la fermeture. Le code est demandé seulement si la personne identifiée
     * ne peut pas annuler (sinon son code de visite sert, T3) ; le code tapé
     * ne change pas la personne identifiée (REST-11-P1). `requete(choix)`
     * rend ce qui part au serveur. Rend `{reponse, choix}`, ou faux. */
    async aiteFenetreAnnulation({ titre, sousTitre, sousTitreCode, quantites = [], requete }) {
        if (this.aiteAnnulationEnCours) {
            return false;
        }
        this.aiteAnnulationEnCours = true;
        try {
            const motifs = await this.aiteMotifs();
            if (!motifs) {
                return false;
            }
            const codeRequis = !(this.aitePeut("annuler_envoye") && this.aiteCodeVisite);
            let reponse = null;
            const choix = await makeAwaitable(this.dialog, AiteAnnulationPopup, {
                titre,
                sousTitre: (codeRequis ? sousTitreCode : sousTitre) || "",
                quantites,
                codeRequis,
                motifs,
                reconnaitre: (code) => {
                    const employe = this.aiteEmployeParCode(code);
                    if (!employe) {
                        return MESSAGES.R1;
                    }
                    if (!this.aiteEmployePeut(employe, "annuler_envoye")) {
                        this.notification.add(MESSAGES.R8, { type: "danger" });
                        return false;
                    }
                    return employe;
                },
                envoyer: async (demande) => {
                    const resultat = await this.aiteDemanderAnnulation({
                        ...requete(demande),
                        ...demande,
                        code: demande.code || this.aiteCodeVisite,
                    });
                    if (resultat && typeof resultat === "object") {
                        reponse = resultat;
                        return true;
                    }
                    return resultat;
                },
            });
            return choix && reponse ? { reponse, choix } : false;
        } finally {
            this.aiteAnnulationEnCours = false;
        }
    },

    /** Annuler une part envoyée d'une ligne (⌫ ou « +/- » sous ce qui est
     * parti) : la fenêtre, puis la baisse appliquée aussitôt, le bon
     * d'annulation de cette ligne seule, l'enregistrement et la
     * notification. */
    async aiteAnnulerLigne(line) {
        const order = line?.order_id;
        const envoye = line ? partEnvoyee(line) : 0;
        if (!order || envoye <= 0 || this.aiteAnnulationEnCours) {
            return false;
        }
        // Le serveur doit savoir ce qui est parti avant de l'annuler.
        await this.aiteQuitterAddition(order);
        const uuid = line.uuid;
        const produit = line.get_full_product_name();
        order.uiState.aiteDemandes = order.uiState.aiteDemandes || {};
        const demande = (order.uiState.aiteDemandes[uuid] ||= uuidv4());
        const entieres = Array.from({ length: Math.floor(envoye) }, (_v, i) => i + 1);
        const quantites = entieres.at(-1) === envoye ? entieres : [...entieres, envoye];
        const resultat = await this.aiteFenetreAnnulation({
            titre: TITRES.annulerProduit(produit, this.aiteNomAddition(order)),
            sousTitre: TEXTES.dejaEnvoye(envoye),
            sousTitreCode: MESSAGES.R9(envoye, produit),
            quantites,
            requete: (choix) => ({
                orderIds: [order.id],
                lignes: [{ uuid, quantite: choix.quantite || envoye }],
                demande,
                nature: "produit",
            }),
        });
        if (!resultat) {
            return false;
        }
        // Une demande renvoyée (réponse perdue) : la quantité annulée la
        // première fois, que le serveur rend, fait foi.
        const quantite = resultat.reponse.quantites?.[uuid] || resultat.choix.quantite || envoye;
        const ligne = order.lines.find((l) => l.uuid === uuid);
        if (ligne) {
            order.uiState.aiteAutorisation = true;
            try {
                const reste = ligne.get_quantity() - quantite;
                if (reste > 0) {
                    ligne.set_quantity(reste);
                } else {
                    order.removeOrderline(ligne);
                }
            } finally {
                order.uiState.aiteAutorisation = false;
            }
        }
        delete order.uiState.aiteDemandes[uuid];
        const imprime = await this.aiteBonDAnnulation(order, uuid, quantite);
        await this.aiteSynchroniser(order);
        const texte = TEXTES.annulationFaite(quantite, produit, resultat.reponse.superieur_nom);
        this.notification.add(imprime ? `${texte} ${TEXTES.bonEnvoye}` : texte, { type: "info" });
        return true;
    },

    /** Le bon d'annulation de la seule ligne annulée (REST-11 critère 1), et
     * ce qui est parti pour elle mis à jour. Les autres produits de la table
     * pas encore envoyés ne partent pas avec lui (écart à la partie 4.1, qui
     * prévoyait sendOrderInPreparationUpdateLastChange : celui-ci envoie toute
     * l'addition). Ce qui est parti baisse de la quantité annulée, et de rien
     * d'autre : une part de la ligne pas encore envoyée reste à envoyer (revue
     * de l'incrément 4, constat 2). Rend vrai si un bon est sorti. */
    async aiteBonDAnnulation(order, uuid, quantite) {
        const preparation = order.last_order_preparation_change;
        const ligne = order.lines.find((l) => l.uuid === uuid);
        // Ce qui part sur le bon : la quantité annulée, prise sur ce qui est
        // parti pour cette ligne (une entrée par note envoyée), au format des
        // entrées enregistrées, celui du bon d'annulation d'Odoo.
        const annules = [];
        let aRetirer = Number(quantite) || 0;
        for (const [cle, entree] of Object.entries(preparation.lines || {})) {
            if (cle.startsWith(uuid) || entree?.uuid === uuid) {
                const parti = Number(entree?.quantity) || 0;
                const retire = Math.min(parti, aRetirer);
                aRetirer -= retire;
                if (retire > 1e-9) {
                    annules.push({ ...entree, quantity: retire });
                }
                if (ligne && parti - retire > 1e-9) {
                    entree.quantity = parti - retire;
                } else {
                    delete preparation.lines[cle];
                }
            }
        }
        // Daté au plus tôt de l'envoi connu (`dateDEnvoi`) : sinon, sur une
        // tablette en retard, le serveur garderait l'ancien envoi.
        preparation.metadata = {
            ...(preparation.metadata || {}),
            serverDate: dateDEnvoi(
                serializeDateTime(luxon.DateTime.now()),
                preparation.metadata?.serverDate
            ),
        };
        if (ligne) {
            ligne.saved_quantity = ligne.get_quantity();
            ligne.setHasChange(ligne.get_quantity() > quantiteEnvoyee(ligne) + 1e-9);
        }
        let imprime = false;
        if (this.printers_category_ids_set?.size && annules.length) {
            try {
                imprime = await this.printChanges(order, {
                    new: [],
                    cancelled: annules,
                    noteUpdated: [],
                    generalNote: false,
                    modeUpdate: false,
                });
            } catch (erreur) {
                console.info("Restaurant : bon d'annulation non imprimé", erreur);
            }
        }
        return imprime;
    },

    /** Annuler une table qui porte des produits envoyés : une fenêtre (sans
     * « Combien ? »), le code d'un responsable si besoin, le motif. Rend vrai
     * si le serveur a autorisé (l'addition peut alors être annulée). */
    async aiteAnnulerTable(order) {
        if (!this.aitePorteDesEnvois(order)) {
            return true;
        }
        await this.aiteQuitterAddition(order);
        const liste = this.aiteLignesEnvoyees(order)
            .map((line) => TEXTES.envoi(partEnvoyee(line), line.get_full_product_name()))
            .join(", ");
        order.uiState.aiteDemande ||= uuidv4();
        const resultat = await this.aiteFenetreAnnulation({
            titre: TITRES.annulerTable(this.aiteNomAddition(order)),
            sousTitre: TEXTES.dejaEnvoyeListe(liste),
            sousTitreCode: TEXTES.dejaEnvoyeListe(liste),
            requete: () => ({
                orderIds: [order.id],
                lignes: false,
                demande: order.uiState.aiteDemande,
                nature: "table",
            }),
        });
        if (!resultat) {
            return false;
        }
        this.aiteAnnulationsAutorisees.add(order.uuid);
        return true;
    },

    /** À la fermeture, « Annuler ces tables » : une seule fenêtre et un seul
     * motif pour toutes les tables encore ouvertes (REST-10 critère 9). Sans
     * aucun produit envoyé, rien à autoriser : le serveur note les produits
     * « Annulée sans envoi » au nom de la personne qui ferme (18.0.1.0.26,
     * `aite_noter_fermeture_sans_envoi` ; sans réseau, l'annulation d'Odoo
     * les trace sans code). Rend vrai si l'on peut les annuler. */
    async aiteAnnulerTables(orders, ids = []) {
        const ouvertes = orders.filter((o) => !o.finalized);
        const identifiants = () => [
            ...new Set([
                ...ids.filter((id) => typeof id === "number"),
                ...ouvertes.map((o) => o.id).filter((id) => typeof id === "number"),
            ]),
        ];
        if (!ouvertes.some((o) => this.aitePorteDesEnvois(o))) {
            for (const order of ouvertes) {
                await this.aiteQuitterAddition(order);
            }
            try {
                await this.data.call("pos.order", "aite_noter_fermeture_sans_envoi", [
                    identifiants(),
                ]);
            } catch (erreur) {
                if (!(erreur instanceof ConnectionLostError)) {
                    throw erreur;
                }
            }
            return true;
        }
        for (const order of ouvertes) {
            await this.aiteQuitterAddition(order);
        }
        this.aiteDemandeFermeture ||= uuidv4();
        const resultat = await this.aiteFenetreAnnulation({
            titre: TITRES.annulerTables(this.aiteListeDesTables(ouvertes, ids)),
            requete: () => ({
                orderIds: identifiants(),
                lignes: false,
                demande: this.aiteDemandeFermeture,
                nature: "fermeture",
            }),
        });
        if (!resultat) {
            return false;
        }
        this.aiteDemandeFermeture = null;
        for (const order of ouvertes) {
            this.aiteAnnulationsAutorisees.add(order.uuid);
        }
        return true;
    },

    /** « 4, 5, 99 » : les tables (et numéros) des additions ouvertes connues
     * du serveur (`ids`, à la fermeture) ou qui portent des produits. */
    aiteListeDesTables(orders, ids = []) {
        const noms = orders
            .filter(
                (o) =>
                    !o.finalized &&
                    (ids.includes(o.id) || o.lines.length || o.isBooked || o.table_id)
            )
            .map((o) => String(this.aiteNomAddition(o)))
            .filter(Boolean);
        return [...new Set(noms)]
            .sort((a, b) => a.localeCompare(b, undefined, { numeric: true }))
            .join(", ");
    },

    get aiteAnnulationsAutorisees() {
        if (!this._aiteAnnulationsAutorisees) {
            this._aiteAnnulationsAutorisees = new Set();
        }
        return this._aiteAnnulationsAutorisees;
    },

    /** « Annuler la table » et la corbeille de « Commandes » (T14) : une
     * addition qui porte des produits envoyés ouvre directement notre
     * fenêtre, sans la confirmation d'Odoo ; une addition d'un collègue est
     * refusée (R4). Sans produit envoyé : Odoo. L'addition annulée n'est pas
     * une saisie (drapeau de déplacement posé pendant l'annulation, T19). */
    async onDeleteOrder(order) {
        if (!this.aiteActif || !order) {
            return super.onDeleteOrder(...arguments);
        }
        const refus = this.aiteRefusTableDUnCollegue(order);
        if (refus) {
            this.notification.add(refus, { type: "danger" });
            return false;
        }
        if (!this.aitePorteDesEnvois(order)) {
            return super.onDeleteOrder(...arguments);
        }
        if (!(await this.aiteAnnulerTable(order))) {
            return false;
        }
        const depuisCommandes = this.mainScreen.component?.name === "TicketScreen";
        this.aiteDeplacementEnCours = true;
        try {
            if (!depuisCommandes) {
                // Le plan d'abord, sans addition courante : l'écran de
                // commande, redessiné pendant qu'Odoo retire l'addition de la
                // caisse, tombait faute d'addition (« Cannot read properties
                // of undefined », table en partie envoyée puis « Annuler la
                // table », Odoo 18 du 19/03/2025, contrôle du 20/12/2026).
                this.set_order(null);
                this.showScreen("FloorScreen");
            }
            if (!(await this.deleteOrders([order]))) {
                return false;
            }
            order.uiState.displayed = false;
            if (depuisCommandes) {
                this.afterOrderDeletion();
            }
        } finally {
            this.aiteDeplacementEnCours = false;
        }
        return true;
    },

    /** Filet pour tous les chemins de `deleteOrders` : une annulation déjà
     * autorisée passe ; l'addition absorbée par une réunion est signalée au
     * serveur ; une addition qui porte encore des produits envoyés ouvre la
     * fenêtre d'annulation. */
    async _onBeforeDeleteOrder(order) {
        if (!this.aiteActif) {
            return super._onBeforeDeleteOrder(...arguments);
        }
        if (this.aiteAnnulationsAutorisees.has(order.uuid)) {
            this.aiteAnnulationsAutorisees.delete(order.uuid);
            return super._onBeforeDeleteOrder(...arguments);
        }
        if (this.aiteDeplacementEnCours) {
            if (typeof order.id === "number") {
                try {
                    await this.data.call("pos.order", "aite_marquer_fusion", [order.id]);
                } catch (erreur) {
                    if (!(erreur instanceof ConnectionLostError)) {
                        throw erreur;
                    }
                }
            }
            return super._onBeforeDeleteOrder(...arguments);
        }
        if (this.aitePorteDesEnvois(order)) {
            if (!(await this.aiteAnnulerTable(order))) {
                return false;
            }
            this.aiteAnnulationsAutorisees.delete(order.uuid);
        } else if (!(await this.aiteEnregistrerAvantAnnulation(order))) {
            return false;
        }
        return super._onBeforeDeleteOrder(...arguments);
    },

    /** Avant qu'Odoo annule une addition sans produit envoyé (« Annuler la
     * table », la corbeille de « Commandes », toute suppression qui passe par
     * `deleteOrders`) : si elle porte un produit jamais parti et que le
     * serveur ne la connaît pas telle qu'elle est (lignes saisies dans la
     * même visite, addition jamais enregistrée), elle est d'abord enregistrée,
     * au nom de la personne identifiée. Le serveur, qui reçoit ensuite
     * l'annulation, a ainsi les produits et écrit « Annulée sans envoi ».
     * Défaut du contrôle indépendant du 20/12/2026 : l'addition, créée vide
     * au serveur à l'ouverture de la table, y était annulée sans ligne, et
     * rien n'était tracé. Une addition vide : rien à enregistrer.
     *
     * Sans réseau : l'addition n'est pas annulée, un message le dit ; elle
     * reste avec ses produits, et l'annulation se refait quand le réseau
     * revient. Si le serveur refuse l'enregistrement, son erreur s'affiche et
     * l'addition n'est pas annulée non plus. Rend vrai si l'on peut annuler. */
    async aiteEnregistrerAvantAnnulation(order) {
        if (!order || order.finalized || !porteDuNonEnvoye(order)) {
            return true;
        }
        const employe = this.cashier || null; // pris à l'appel
        await this.aiteAttendreSynchro(order);
        if (typeof order.id === "number" && !this.aiteAModifier(order)) {
            return true;
        }
        const refus = () => {
            this.notification.add(MESSAGES.annulationHorsLigne(this.aiteNomAddition(order)), {
                type: "danger",
            });
            return false;
        };
        try {
            await this.syncAllOrders({
                orders: [order],
                context: { aite_employee_id: employe?.id || false, aite_deplacement: false },
                throw: true,
            });
        } catch (erreur) {
            if (erreur instanceof ConnectionLostError) {
                return refus();
            }
            throw erreur;
        }
        // Filet : une synchronisation écartée sans erreur (addition déjà en
        // cours d'envoi au-delà de l'attente) laisse l'addition inconnue.
        return typeof order.id === "number" || refus();
    },

    // ------------------------------------------------------------------
    // Incrément 5 : le plan en couleurs (REST-17)
    // ------------------------------------------------------------------

    /** Le tic de la minuterie du plan et de l'écran de commande (toutes les
     * 30 secondes) : abonnés à `aiteHorloge`, ils recalculent couleurs et
     * durées sans que personne ne touche l'écran. Un tour l'appelle aussi
     * après avoir avancé l'horloge. */
    aiteTic() {
        this.aiteHorloge = (this.aiteHorloge || 0) + 1;
    },

    /** « vert » ou « orange » pour une table ouverte depuis `minutes`, selon
     * le délai de la caisse (réglage « Délai avant l'orange »). */
    aiteAlerte(minutes) {
        return alerte(minutes, this.config.aite_delai_alerte);
    },

    // ------------------------------------------------------------------
    // Incrément 5 : les produits épuisés (REST-19a, REST-19b critère 4)
    // ------------------------------------------------------------------
    //
    // Le refus est fait aux gestes qui ajoutent (revue de l'incrément 5) :
    // le toucher d'une carte et la lecture d'un code-barres (`aiteGesteAjout`,
    // appelé par l'écran de commande : le premier ajout de ligne du geste est
    // contrôlé dans `addLineToOrder`, ou, pour un produit à variantes, au
    // retour de la fenêtre de configuration, sur la variante choisie), et la
    // hausse d'une quantité au pavé (`OrderSummary._setValue`).
    // `addLineToCurrentOrder` d'Odoo n'est pas touché : des boutons l'appellent
    // pour scinder une ligne sans rien ajouter (« Note cuisine », « Note au
    // client » sur une ligne en partie envoyée), ou pour un devis, des
    // billets, et se servent de la ligne rendue.

    /** Vrai si la caisse refuse les produits suivis épuisés. */
    get aiteRefusEpuise() {
        return this.aiteActif && Boolean(this.config.aite_refus_epuise);
    },

    /** Relit le disponible de tous les produits suivis, en une requête ; une
     * relecture déjà en cours est attendue plutôt que doublée. Rend vrai si
     * la lecture a abouti ; hors connexion ou sur une erreur du serveur, rend
     * faux, sans rien afficher : la caisse vend alors (Q59, partie 8.3). */
    aiteRafraichirStock() {
        if (!this.aiteRefusEpuise || this.data.network?.offline) {
            return Promise.resolve(false);
        }
        if (!this.aiteStockEnCours) {
            this.aiteStockEnCours = this.data
                .call("product.product", "aite_stock_disponible", [this.config.id])
                .then((produits) => {
                    this.aiteStock = { produits: produits || {}, date: Date.now() };
                    return true;
                })
                .catch(() => false)
                .finally(() => {
                    this.aiteStockEnCours = null;
                });
        }
        return this.aiteStockEnCours;
    },

    /** Le disponible connu de `product` (stock de l'entrepôt de la caisse,
     * moins ce qui est parti sur les tables ouvertes de tous les postes) :
     * un nombre ; `null` pour un produit non suivi ; `undefined` si la
     * mémoire est absente ou a plus de 60 secondes (T20). */
    aiteDisponible(product) {
        if (!this.aiteStock || Date.now() - this.aiteStock.date > MEMOIRE_STOCK) {
            return undefined;
        }
        const disponible = this.aiteStock.produits[product.id];
        return typeof disponible === "number" ? disponible : null;
    },

    /** Ce que l'addition `order` porte de `product` sans l'avoir envoyé
     * (le serveur, lui, a déjà retiré ce qui est parti). */
    aiteNonEnvoye(order, product) {
        return (order?.lines || [])
            .filter((line) => line.get_product()?.id === product.id)
            .reduce((total, line) => total + Math.max(0, line.get_quantity() - partEnvoyee(line)), 0);
    },

    /** La décision qui n'attend pas le serveur : vrai pour un réglage
     * décoché, un produit sans « Suivre l'inventaire » (chargé avec la
     * carte), un poste hors connexion, ou un reste connu de plus de 2 et
     * suffisant ; sinon `null` : il faut relire le stock. Jamais faux : la
     * caisse ne refuse qu'après une relecture qui a abouti. */
    aiteDecisionImmediate(order, product, quantite) {
        if (!this.aiteRefusEpuise || !product || !(quantite > 0)) {
            return true;
        }
        if (!product.is_storable) {
            return true; // plat, pizza, café : jamais refusé, sans lire le stock
        }
        if (this.data.network?.offline) {
            return true; // Q59 : hors connexion, on vend
        }
        const disponible = this.aiteDisponible(product);
        if (disponible === null) {
            return true; // absent de la réponse du serveur : kit de Fabrication
        }
        if (disponible === undefined) {
            return null; // mémoire absente ou périmée
        }
        const reste = disponible - this.aiteNonEnvoye(order, product);
        return reste > SEUIL_STOCK && reste >= quantite ? true : null;
    },

    /** Vrai si `quantite` de `product` peut encore s'ajouter à `order` :
     * reste = disponible − ce que l'addition porte sans l'avoir envoyé. À 2
     * ou moins, ou quand la quantité dépasse le reste connu, le serveur est
     * relu avant de décider (une entrée de stock est vue aussitôt, REST-19
     * critère 2). Hors connexion, ou si la relecture n'aboutit pas, on vend
     * (Q59). */
    async aiteProduitDisponible(order, product, quantite) {
        if (this.aiteDecisionImmediate(order, product, quantite)) {
            return true;
        }
        if (!(await this.aiteRafraichirStock())) {
            return true;
        }
        const disponible = this.aiteStock.produits[product.id];
        if (typeof disponible !== "number") {
            return true;
        }
        return disponible - this.aiteNonEnvoye(order, product) >= quantite;
    },

    /** R11, sous le titre « Produit épuisé » (REST-19 critère 1). */
    aiteNotifierEpuise(product) {
        this.notification.add(MESSAGES.R11(product.display_name || product.name), {
            type: "danger",
            title: TITRES.produitEpuise,
        });
    },

    /** Un geste qui ajoute un produit (toucher d'une carte, code-barres),
     * appelé par l'écran de commande. Les gestes passent l'un après l'autre :
     * au double toucher sur la dernière bouteille, le second voit la ligne du
     * premier (sinon tous deux attendraient la même relecture du serveur et
     * passeraient). L'attente du précédent est bornée à 10 secondes. Le
     * premier ajout de ligne du geste est contrôlé (`addLineToOrder`). */
    async aiteGesteAjout(ajouter) {
        if (!this.aiteRefusEpuise) {
            return ajouter();
        }
        const precedent = this.aiteAjoutEnCours;
        let liberer;
        const courant = new Promise((resolve) => (liberer = resolve));
        this.aiteAjoutEnCours = courant;
        try {
            if (precedent) {
                await Promise.race([
                    precedent,
                    new Promise((resolve) => setTimeout(resolve, ATTENTE_AJOUT)),
                ]);
            }
            this.aiteControleAjout = true;
            return await ajouter();
        } finally {
            this.aiteControleAjout = false;
            liberer();
            if (this.aiteAjoutEnCours === courant) {
                this.aiteAjoutEnCours = null;
            }
        }
    },

    /** Le premier ajout de ligne d'un geste (`aiteGesteAjout`) : un produit
     * suivi qui n'en a plus n'est pas ajouté (R11) ; un plat sans suivi se
     * vend toujours (critère 3). Un produit à configurer est contrôlé au
     * retour de la fenêtre de configuration, sur la variante choisie. */
    async addLineToOrder(vals, order, opts = {}, configure = true) {
        if (!this.aiteControleAjout) {
            return super.addLineToOrder(...arguments);
        }
        this.aiteControleAjout = false; // les lignes suivantes du geste ne sont pas des touchers
        const product =
            typeof vals.product_id === "number"
                ? this.models["product.product"].get(vals.product_id)
                : vals.product_id;
        if (!product) {
            return super.addLineToOrder(...arguments);
        }
        if (product.isConfigurable() && configure) {
            // Odoo 18 publié avant le 02/05/2025 (commit 4baf55a5d) ne passe
            // pas `opts` à `openConfigurator` : l'addition à contrôler y est
            // aussi lue sur la caisse, le temps de cet ajout.
            this.aiteControleStockVariante = order;
            try {
                return await super.addLineToOrder(
                    vals, order, { ...opts, aiteControleStock: order }, configure
                );
            } finally {
                this.aiteControleStockVariante = null;
            }
        }
        if (!(await this.aiteProduitDisponible(order, product, this.aiteQuantiteAjoutee(vals, opts)))) {
            this.aiteNotifierEpuise(product);
            return;
        }
        return super.addLineToOrder(...arguments);
    },

    /** La quantité qu'un geste ajoute : 1, celle d'un code-barres de quantité
     * ou de poids, ou celle de l'emballage lu. */
    aiteQuantiteAjoutee(vals, opts = {}) {
        let quantite = vals.qty === undefined ? 1 : Number(vals.qty);
        const code = opts.code;
        if (code && ["quantity", "weight"].includes(code.type)) {
            quantite = Number(code.value);
        }
        const emballage = code && this.models["product.packaging"]?.getAllBy("barcode")[code.code];
        if (emballage) {
            quantite = emballage.qty;
        }
        return quantite;
    },

    /** Le bandeau d'informations de la fenêtre de configuration relit le
     * produit 500 ms après le dernier choix, même si la fenêtre est déjà
     * fermée (Odoo n'annule pas cette lecture différée). En mode, « J'envoie »
     * ramène au plan, où il n'y a plus d'addition courante : Odoo y lirait
     * `order.pricelist_id` et la caisse afficherait « Oups ! ». Sans addition
     * courante, rien n'est lu (le bandeau n'affiche rien). Trouvé par le tour
     * AiteEpuiseVarianteTour (revue de l'incrément 5). */
    async getProductInfo(product, quantity, priceExtra = 0) {
        if (this.aiteActif && !this.get_order()) {
            return null;
        }
        return super.getProductInfo(...arguments);
    },

    /** La fenêtre de configuration d'un produit touché : la variante choisie
     * est contrôlée (revue de l'incrément 5, constat 3). Refusée : R11 à son
     * nom, et rien n'est ajouté (Odoo n'ajoute rien sans réponse). */
    async openConfigurator(product, opts = {}) {
        const payload = await super.openConfigurator(...arguments);
        const order = opts.aiteControleStock || this.aiteControleStockVariante;
        if (!payload || !order) {
            return payload;
        }
        const variante =
            this.models["product.product"]
                .filter((p) => p.raw?.product_template_variant_value_ids?.length > 0)
                .find((p) =>
                    p.raw.product_template_variant_value_ids.every((v) =>
                        payload.attribute_value_ids.includes(v)
                    )
                ) || product;
        if (!(await this.aiteProduitDisponible(order, variante, payload.qty || 1))) {
            this.aiteNotifierEpuise(variante);
            return null;
        }
        return payload;
    },
});
