/* global posmodel, odoo */
/** Incrément 4 : verrou après envoi, code d'un responsable, motifs
 * (spécification, partie 6.3). AiteAnnulationTour, AiteAnnulerTableTour,
 * AiteDeplacementTour, AiteFermetureTour, AiteFermetureSansEnvoiTour,
 * AiteAnnulerTableSansEnvoiTour, AiteSupprimerSansEnvoiTour,
 * AiteAnnulerTableEnPartieEnvoyeeTour, AiteAnnulerTableSansEnvoiHorsLigneTour
 * (18.0.1.0.26) ; et AiteArdoiseSansModeTour (AH-02 :
 * en mode, pas de bouton d'ardoise sans mode « ardoise », même pour le
 * manager) ; AiteMoinsTour (revue de l'incrément 4, constats 1 et 2 : la
 * touche « +/- »). Les vérifications côté serveur sont faites en Python après
 * chaque tour (test_tours.py, TestToursAnnulation). */
import * as Chrome from "@point_of_sale/../tests/tours/utils/chrome_util";
import * as ProductScreen from "@point_of_sale/../tests/tours/utils/product_screen_util";
import * as PaymentScreen from "@point_of_sale/../tests/tours/utils/payment_screen_util";
import * as FloorScreen from "@pos_restaurant/../tests/tours/utils/floor_screen_util";
import * as SplitBillScreen from "@pos_restaurant/../tests/tours/utils/split_bill_screen_util";
import * as Aite from "@aite_pos_restaurant/../tests/tours/aite_util";
import { registry } from "@web/core/registry";

/** Toucher une table du plan, taper le code ; une table libre demande aussi
 * le nombre de personnes. */
function ouvrir(table, code, personnes = null) {
    return [
        FloorScreen.clickTable(table),
        ...Aite.taperCode(code),
        ...(personnes ? Aite.personnes(personnes) : []),
        ...Aite.ecranCommande(),
    ];
}

function annulerLaTable() {
    return [
        Aite.ouvrirActions(),
        {
            content: "« Annuler la table »",
            trigger: ".modal .control-buttons-modal button:has(.fa-trash)",
            run: "click",
        },
    ];
}

registry.category("web_tour.tours").add("AiteAnnulationTour", {
    steps: () =>
        [
            ...Aite.planVerrouille(),
            // Awa envoie 3 Coca-Cola, puis en saisit une 4ᵉ (même ligne).
            ...ouvrir("5", "1111", "4"),
            ProductScreen.clickDisplayedProduct("Coca-Cola"),
            ProductScreen.clickDisplayedProduct("Coca-Cola"),
            ProductScreen.clickDisplayedProduct("Coca-Cola"),
            Aite.jEnvoie(),
            ...Aite.planVerrouille(),
            ...ouvrir("5", "1111"),
            ProductScreen.clickDisplayedProduct("Coca-Cola"),
            Aite.quantiteDeLaLigne("Coca-Cola", 4),
            // ⌫ ⌫ : la 4ᵉ, pas encore envoyée, part librement (Q34).
            ProductScreen.clickNumpad("⌫"),
            ProductScreen.clickNumpad("⌫"),
            Aite.quantiteDeLaLigne("Coca-Cola", 3),
            Aite.pasDePopupAnnulation(),
            // « 1 » tapé sur la ligne envoyée : rien (chiffre sous l'envoyé ignoré).
            ProductScreen.clickNumpad("1"),
            Aite.quantiteDeLaLigne("Coca-Cola", 3),
            Aite.pasDePopupAnnulation(),
            // ⌫ ⌫ : la fenêtre d'annulation.
            ProductScreen.clickNumpad("⌫"),
            ProductScreen.clickNumpad("⌫"),
            ...Aite.popupAnnulation(
                Aite.titre("annulerProduit", "Coca-Cola", 5),
                Aite.messageDe("R9", 3, "Coca-Cola")
            ),
            ...Aite.combien("2", ["1", "2", "3"]),
            // Le code d'un serveur : R8, la fenêtre attend un autre code.
            ...Aite.codeAnnulation("2222"),
            Aite.notificationDanger("R8"),
            ...Aite.codeAnnulation("4444"),
            ...Aite.motif(0),
            Aite.pasDePopupAnnulation(),
            Aite.notification(Aite.texte("annulationFaite", 2, "Coca-Cola", "Paul")),
            Aite.quantiteDeLaLigne("Coca-Cola", 1),
            // REST-11-P1 : la personne identifiée ne change pas.
            Aite.identifie("Awa"),
            { content: "le nom d'Awa toujours en haut", trigger: ".pos-rightheader .cashier-name" },
            // Le filet du modèle : une baisse sous l'envoyé sans autorisation
            // est refusée, avec R9.
            Aite.verifier("set_quantity refuse une baisse sous l'envoyé", () => {
                const ligne = posmodel.get_order().lines[0];
                const refus = ligne.set_quantity(0);
                return (refus?.title === "Produit déjà envoyé" && ligne.get_quantity() === 1) ||
                    JSON.stringify(refus);
            }),
            Aite.verifier("removeOrderline refuse une ligne envoyée", () => {
                const order = posmodel.get_order();
                return (order.removeOrderline(order.lines[0]) === false && order.lines.length === 1) ||
                    "ligne retirée";
            }),
            Chrome.clickPlanButton(),
            ...Aite.planVerrouille(),
        ].flat(),
});

registry.category("web_tour.tours").add("AiteAnnulerTableTour", {
    steps: () =>
        [
            ...Aite.planVerrouille(),
            // Awa : table 5, Coca-Cola et Water envoyés.
            ...ouvrir("5", "1111", "4"),
            ProductScreen.clickDisplayedProduct("Coca-Cola"),
            ProductScreen.clickDisplayedProduct("Water"),
            Aite.jEnvoie(),
            ...Aite.planVerrouille(),
            ...ouvrir("5", "1111"),
            // « Annuler la table » : notre fenêtre directement, sans la
            // confirmation d'Odoo (T14).
            ...annulerLaTable(),
            ...Aite.popupAnnulation(Aite.titre("annulerTable", 5)),
            Aite.verifier(
                "pas de confirmation d'Odoo : une seule fenêtre",
                () => document.querySelectorAll(".modal .modal-dialog").length === 1
            ),
            ...Aite.codeAnnulation("4444"),
            ...Aite.motif(1),
            ...Aite.planVerrouille(),
            Aite.tableLibre(5),
            // Paul seul (chef de salle) : son code tapé au toucher de la table
            // sert aussi à l'annulation (T3) — 8 touches.
            ...ouvrir("4", "4444", "2"),
            ProductScreen.clickDisplayedProduct("Coca-Cola"),
            Aite.jEnvoie(),
            ...Aite.planVerrouille(),
            ...ouvrir("4", "4444"),
            ...annulerLaTable(),
            ...Aite.popupAnnulation(Aite.titre("annulerTable", 4)),
            Aite.pasDeCodeAnnulation(),
            ...Aite.motif(0),
            ...Aite.planVerrouille(),
            Aite.tableLibre(4),
        ].flat(),
});

registry.category("web_tour.tours").add("AiteDeplacementTour", {
    steps: () =>
        [
            ...Aite.planVerrouille(),
            // Table 5 : 2 Coca-Cola et 1 Water envoyés ; table 4 : 1 Coca-Cola envoyé.
            ...ouvrir("5", "1111", "4"),
            ProductScreen.clickDisplayedProduct("Coca-Cola"),
            ProductScreen.clickDisplayedProduct("Coca-Cola"),
            ProductScreen.clickDisplayedProduct("Water"),
            Aite.jEnvoie(),
            ...Aite.planVerrouille(),
            ...ouvrir("4", "1111", "2"),
            ProductScreen.clickDisplayedProduct("Coca-Cola"),
            Aite.jEnvoie(),
            ...Aite.planVerrouille(),
            // Diviser la table 5 : le Water dans la part « 5B », sans fenêtre.
            ...ouvrir("5", "1111"),
            Aite.ouvrirActions(),
            {
                content: "« Diviser l'addition »",
                trigger: ".modal .control-buttons-modal button:has(.fa-files-o)",
                run: "click",
            },
            { content: "l'écran de division", trigger: ".splitbill-screen" },
            SplitBillScreen.clickOrderline("Water"),
            ...SplitBillScreen.clickPay(),
            ...Aite.ecranCommande(),
            Aite.pasDePopupAnnulation(),
            // Réunir la table 5 (2 Coca-Cola) à la table 4, sans fenêtre.
            Chrome.clickPlanButton(),
            ...Aite.planVerrouille(),
            ...ouvrir("5", "1111"),
            ...Aite.deplacer(),
            FloorScreen.clickTable("4"),
            ...Aite.ecranCommande(),
            Aite.pasDePopupAnnulation(),
            Aite.verifier(
                "la table 4 a les 3 Coca-Cola",
                () =>
                    (posmodel.get_order()?.table_id?.table_number === 4 &&
                        posmodel.get_order().lines.reduce((s, l) => s + l.get_quantity(), 0) === 3) ||
                    "table 4 incomplète"
            ),
            Aite.tableLibre(5),
            Chrome.clickPlanButton(),
            ...Aite.planVerrouille(),
        ].flat(),
});

registry.category("web_tour.tours").add("AiteFermetureTour", {
    steps: () =>
        [
            ...Aite.planVerrouille(),
            // Deux tables ouvertes, chacune avec un produit envoyé.
            ...ouvrir("5", "1111", "2"),
            ProductScreen.clickDisplayedProduct("Coca-Cola"),
            Aite.jEnvoie(),
            ...Aite.planVerrouille(),
            ...ouvrir("4", "1111", "3"),
            ProductScreen.clickDisplayedProduct("Water"),
            Aite.jEnvoie(),
            ...Aite.planVerrouille(),
            // Paul ferme la caisse.
            Chrome.clickMenuButton(),
            Aite.entreeDuMenu("Close Register"),
            ...Aite.taperCode("4444"),
            {
                content: "les espèces comptées",
                trigger: ".modal .close-pos-popup .cash-input input",
                run: "edit 0",
            },
            {
                content: "« Fermer la caisse »",
                trigger: ".modal .close-pos-popup button.highlight.btn-primary",
                run: "click",
            },
            // Deux tables encore ouvertes : notre message, « Annuler ces tables ».
            Aite.verifier("le message des tables encore ouvertes", () => {
                const corps = [...document.querySelectorAll(".modal .modal-body")].map((b) =>
                    b.textContent.trim()
                );
                const attendu = Aite.texte("tablesOuvertes", 2, "4, 5")();
                return corps.some((c) => c === attendu) || corps.join(" | ");
            }),
            {
                content: "« Annuler ces tables » (bouton secondaire de la fenêtre)",
                trigger: ".modal:not(.o_inactive_modal) .modal-footer .btn-secondary",
                run: "click",
            },
            ...Aite.popupAnnulation(Aite.titre("annulerTables", "4, 5")),
            // Le code de Paul est déjà tapé : le motif seul.
            Aite.pasDeCodeAnnulation(),
            { content: "« Pourquoi ? »", trigger: ".modal .aite-annulation-motifs" },
            Aite.rechargement({
                content: "« Client parti » : les tables sont annulées, la caisse se ferme",
                trigger: ".modal .aite-annulation-motifs [data-aite-motif-id]:eq(1)",
                run: "click",
            }),
            // La page se recharge : une nouvelle session, en contrôle
            // d'ouverture (la fenêtre du code s'ouvre d'elle-même).
            Aite.popupCode(),
            Aite.titreDeLaFenetre(Aite.titre("ouvrir")),
        ].flat(),
});

/** 18.0.1.0.26 (décision du Messager du 20/12/2026 : « Tracer aussi
 * l'annulation des additions jamais envoyées ») : une table servie sans
 * « J'envoie », puis « Annuler ces tables » à la fermeture. Aucun produit
 * envoyé : pas de fenêtre d'annulation (aucun geste en plus) ; le serveur
 * note les produits « Annulée sans envoi » au nom de Paul, qui ferme
 * (vérifié en Python). */
registry.category("web_tour.tours").add("AiteFermetureSansEnvoiTour", {
    steps: () =>
        [
            ...Aite.planVerrouille(),
            ...ouvrir("4", "1111", "2"),
            ProductScreen.clickDisplayedProduct("Water"),
            ProductScreen.clickDisplayedProduct("Water"),
            Chrome.clickPlanButton(),
            ...Aite.planVerrouille(),
            Chrome.clickMenuButton(),
            Aite.entreeDuMenu("Close Register"),
            ...Aite.taperCode("4444"),
            {
                content: "les espèces comptées",
                trigger: ".modal .close-pos-popup .cash-input input",
                run: "edit 0",
            },
            {
                content: "« Fermer la caisse »",
                trigger: ".modal .close-pos-popup button.highlight.btn-primary",
                run: "click",
            },
            Aite.verifier("le message de la table encore ouverte", () => {
                const corps = [...document.querySelectorAll(".modal .modal-body")].map((b) =>
                    b.textContent.trim()
                );
                const attendu = Aite.texte("tablesOuvertes", 1, "4")();
                return corps.some((c) => c === attendu) || corps.join(" | ");
            }),
            Aite.rechargement({
                content: "« Annuler ces tables » : rien d'envoyé, pas de fenêtre ; la caisse se ferme",
                trigger: ".modal:not(.o_inactive_modal) .modal-footer .btn-secondary",
                run: "click",
            }),
            Aite.popupCode(),
            Aite.titreDeLaFenetre(Aite.titre("ouvrir")),
        ].flat(),
});

/** La confirmation d'Odoo (« Lignes de commande existantes ») d'une
 * addition qui a des produits mais rien d'envoyé : « Ok ». */
const CONFIRMATION =
    ".modal:not(.o_inactive_modal):not(:has(.control-buttons-modal))" +
    ":not(:has(.aite-annulation-popup)):not(:has(.aite-code-popup))";

function confirmationDOdoo() {
    return [
        {
            content: "la confirmation d'Odoo",
            trigger: `${CONFIRMATION} .modal-body:contains('?')`,
        },
        {
            content: "« Ok »",
            trigger: `${CONFIRMATION} .modal-footer .btn-primary`,
            run: "click",
        },
    ];
}

/** Contrôle indépendant du 20/12/2026 (défaut bloquant de 18.0.1.0.26) : la
 * table 4 saisie (2 Water) sans « J'envoie », puis « Annuler la table » dans
 * la MÊME visite. L'addition, créée vide au serveur à l'ouverture de la
 * table, y arrivait sans ligne : rien au journal. Maintenant, elle est
 * enregistrée avant d'être annulée : « Annulée sans envoi » (vérifié en
 * Python). Puis la table 2 ouverte et annulée sans rien : pas de
 * confirmation, rien au journal. */
registry.category("web_tour.tours").add("AiteAnnulerTableSansEnvoiTour", {
    steps: () =>
        [
            ...Aite.planVerrouille(),
            ...ouvrir("4", "1111", "2"),
            ProductScreen.clickDisplayedProduct("Water"),
            ProductScreen.clickDisplayedProduct("Water"),
            Aite.quantiteDeLaLigne("Water", 2),
            ...annulerLaTable(),
            ...confirmationDOdoo(),
            Aite.pasDePopupAnnulation(),
            ...Aite.planVerrouille(),
            Aite.tableLibre(4),
            // Une addition vide : ni confirmation ni trace.
            ...ouvrir("2", "1111", "2"),
            ...annulerLaTable(),
            ...Aite.planVerrouille(),
            Aite.tableLibre(2),
        ].flat(),
});

/** Le même défaut par la corbeille de « Commandes » : la table 5 saisie
 * (1 Coca-Cola), la liste des commandes ouverte depuis l'écran de commande,
 * la corbeille de cette addition, « Ok ». */
registry.category("web_tour.tours").add("AiteSupprimerSansEnvoiTour", {
    steps: () =>
        [
            ...Aite.planVerrouille(),
            ...ouvrir("5", "1111", "4"),
            ProductScreen.clickDisplayedProduct("Coca-Cola"),
            Aite.quantiteDeLaLigne("Coca-Cola", 1),
            Aite.verifier("la référence de l'addition est notée", () => {
                window.aiteReferenceSupprimee = posmodel.get_order().pos_reference;
                return Boolean(window.aiteReferenceSupprimee) || "pas de référence";
            }),
            Chrome.clickMenuButton(),
            Aite.entreeDuMenu("Orders"),
            { content: "la liste des commandes", trigger: ".pos .ticket-screen" },
            {
                content: "la corbeille de l'addition de la table 5",
                trigger: ".ticket-screen .orders > .order-row .col[name='delete']",
                run() {
                    const rangee = [
                        ...document.querySelectorAll(".ticket-screen .orders > .order-row"),
                    ].find((r) => r.textContent.includes(window.aiteReferenceSupprimee));
                    if (!rangee) {
                        throw new Error("addition absente de la liste");
                    }
                    rangee.querySelector(".col[name='delete']").click();
                },
            },
            ...confirmationDOdoo(),
            Aite.pasDePopupAnnulation(),
            Aite.verifier(
                "l'addition supprimée n'est plus dans la caisse",
                () =>
                    !posmodel.models["pos.order"].find(
                        (o) => o.pos_reference === window.aiteReferenceSupprimee && !o.finalized
                    ) || "encore là"
            ),
            Chrome.clickPlanButton(),
            ...Aite.planVerrouille(),
            Aite.tableLibre(5),
        ].flat(),
});

/** Une addition en partie envoyée (Coca-Cola parti, Water saisi ensuite) :
 * « Annuler la table » ouvre la fenêtre, code et motif ; le journal a le
 * Coca-Cola (« table ») et le Water (« Annulée sans envoi »), chacun une
 * seule fois (vérifié en Python). */
registry.category("web_tour.tours").add("AiteAnnulerTableEnPartieEnvoyeeTour", {
    steps: () =>
        [
            ...Aite.planVerrouille(),
            ...ouvrir("5", "1111", "4"),
            ProductScreen.clickDisplayedProduct("Coca-Cola"),
            Aite.jEnvoie(),
            ...Aite.planVerrouille(),
            ...ouvrir("5", "1111"),
            ProductScreen.clickDisplayedProduct("Water"),
            ...annulerLaTable(),
            ...Aite.popupAnnulation(Aite.titre("annulerTable", 5)),
            ...Aite.codeAnnulation("4444"),
            ...Aite.motif(1),
            ...Aite.planVerrouille(),
            Aite.tableLibre(5),
        ].flat(),
});

/** Sans réseau : l'addition saisie sans envoi n'est pas annulée (ses
 * produits n'ont jamais atteint le serveur, la trace serait perdue) ; un
 * message le dit, l'addition reste avec ses produits. Le réseau revenu,
 * « Annuler la table » passe et la trace est écrite (vérifié en Python). */
registry.category("web_tour.tours").add("AiteAnnulerTableSansEnvoiHorsLigneTour", {
    steps: () =>
        [
            ...Aite.planVerrouille(),
            ...ouvrir("4", "1111", "2"),
            ProductScreen.clickDisplayedProduct("Water"),
            Aite.verifier("le poste perd le réseau", () => {
                posmodel.data.network.offline = true;
                return true;
            }),
            ...annulerLaTable(),
            ...confirmationDOdoo(),
            Aite.notificationDanger("annulationHorsLigne", "4"),
            ...Aite.ecranCommande(),
            Aite.quantiteDeLaLigne("Water", 1),
            Aite.verifier("le réseau revient", () => {
                posmodel.data.network.offline = false;
                return true;
            }),
            ...annulerLaTable(),
            ...confirmationDOdoo(),
            ...Aite.planVerrouille(),
            Aite.tableLibre(4),
        ].flat(),
});

registry.category("web_tour.tours").add("AiteArdoiseSansModeTour", {
    steps: () =>
        [
            ...ouvrir("5", "5555", "2"),
            ProductScreen.clickDisplayedProduct("Coca-Cola"),
            Aite.jEncaisse(),
            PaymentScreen.isShown(),
            { content: "les modes sont affichés", trigger: ".payment-screen .paymentmethod" },
            Aite.verifier(
                "pas de « Mettre sur ardoise » sans mode « ardoise », même pour le manager",
                () => !document.querySelector(".payment-screen .aite-credit-btn")
            ),
        ].flat(),
});

/** Ce qui est parti pour la ligne (`utils/envoi.js`), lu dans le module de
 * la caisse au moment de l'étape : les tours sont aussi chargés dans la
 * gestion, où ce module n'existe pas (pas d'import, comme aite_util.js). */
function quantiteEnvoyee(ligne) {
    return odoo.loader.modules.get("@aite_pos_restaurant/utils/envoi").quantiteEnvoyee(ligne);
}

/** La ligne du produit `nom` de l'addition courante. */
function ligneDe(nom) {
    return posmodel.get_order()?.lines.find((l) => l.get_product().name === nom);
}

registry.category("web_tour.tours").add("AiteMoinsTour", {
    steps: () =>
        [
            ...Aite.planVerrouille(),
            // Awa envoie 3 Coca-Cola.
            ...ouvrir("5", "1111", "4"),
            ProductScreen.clickDisplayedProduct("Coca-Cola"),
            ProductScreen.clickDisplayedProduct("Coca-Cola"),
            ProductScreen.clickDisplayedProduct("Coca-Cola"),
            Aite.jEnvoie(),
            ...Aite.planVerrouille(),
            ...ouvrir("5", "1111"),
            // Constat 1 : une Water neuve puis « +/- » ne donne pas une ligne
            // négative (qui baisserait l'addition sans code) : comme ⌫, la
            // ligne pas encore envoyée s'en va.
            ProductScreen.clickDisplayedProduct("Water"),
            Aite.quantiteDeLaLigne("Water", 1),
            ProductScreen.clickNumpad("+/-"),
            Aite.pasDePopupAnnulation(),
            Aite.verifier("aucune ligne négative : la Water neuve est retirée", () => {
                const lignes = posmodel.get_order().lines;
                return (
                    (lignes.length === 1 && lignes[0].get_quantity() === 3) ||
                    JSON.stringify(lignes.map((l) => [l.get_product().name, l.get_quantity()]))
                );
            }),
            // Le filet du modèle : une quantité négative hors remboursement
            // est refusée, même sur une ligne pas encore envoyée.
            ProductScreen.clickDisplayedProduct("Water"),
            Aite.quantiteDeLaLigne("Water", 1),
            Aite.verifier("set_quantity refuse une quantité négative", () => {
                const ligne = ligneDe("Water");
                const refus = ligne.set_quantity(-1);
                return (
                    (refus?.title === Aite.titre("quantiteNegative")() &&
                        ligne.get_quantity() === 1) ||
                    JSON.stringify([refus, ligne.get_quantity()])
                );
            }),
            ProductScreen.clickNumpad("⌫"),
            ProductScreen.clickNumpad("⌫"),
            Aite.verifier("la Water neuve est retirée par ⌫", () => !ligneDe("Water") || "Water"),
            // Constat 2 : une 4ᵉ Coca-Cola, pas encore envoyée ; « +/- » la
            // retire d'abord, comme ⌫ (pas de fenêtre).
            ProductScreen.clickDisplayedProduct("Coca-Cola"),
            Aite.quantiteDeLaLigne("Coca-Cola", 4),
            ProductScreen.clickNumpad("+/-"),
            Aite.pasDePopupAnnulation(),
            Aite.quantiteDeLaLigne("Coca-Cola", 3),
            // « +/- » sur la ligne entièrement partie : la fenêtre d'annulation.
            ProductScreen.clickNumpad("+/-"),
            ...Aite.popupAnnulation(
                Aite.titre("annulerProduit", "Coca-Cola", 5),
                Aite.messageDe("R9", 3, "Coca-Cola")
            ),
            ...Aite.combien("1", ["1", "2", "3"]),
            ...Aite.codeAnnulation("4444"),
            ...Aite.motif(0),
            Aite.pasDePopupAnnulation(),
            Aite.quantiteDeLaLigne("Coca-Cola", 2),
            Aite.verifier("2 Coca-Cola parties, rien à envoyer", () => {
                const envoye = quantiteEnvoyee(ligneDe("Coca-Cola"));
                const changements = posmodel.getOrderChanges().count;
                return (envoye === 2 && changements === 0) || JSON.stringify([envoye, changements]);
            }),
            // La fenêtre ouverte sur une ligne qui a encore une part pas
            // envoyée (2 parties, 1 neuve) : seule la part partie baisse ; la
            // neuve reste à envoyer, sans bon (le serveur le sait aussi).
            ProductScreen.clickDisplayedProduct("Coca-Cola"),
            Aite.quantiteDeLaLigne("Coca-Cola", 3),
            {
                content: "la fenêtre d'annulation sur la ligne de 3, dont 2 parties",
                trigger: "body",
                run: () => {
                    posmodel.aiteAnnulerLigne(ligneDe("Coca-Cola"));
                },
            },
            ...Aite.popupAnnulation(null, Aite.messageDe("R9", 2, "Coca-Cola")),
            ...Aite.combien("1", ["1", "2"]),
            ...Aite.codeAnnulation("4444"),
            ...Aite.motif(0),
            Aite.pasDePopupAnnulation(),
            Aite.quantiteDeLaLigne("Coca-Cola", 2),
            Aite.verifier("1 Coca-Cola partie, 1 à envoyer", () => {
                const envoye = quantiteEnvoyee(ligneDe("Coca-Cola"));
                const changements = posmodel.getOrderChanges().count;
                return (envoye === 1 && changements === 1) || JSON.stringify([envoye, changements]);
            }),
            Aite.jEnvoie(),
            ...Aite.planVerrouille(),
        ].flat(),
});
