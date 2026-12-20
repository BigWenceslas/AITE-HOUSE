/* global posmodel */
/** Garder l'employé identifié (demande du Messager du 19/12/2026 : « pour le
 * code des serveurs et caissières, on doit pouvoir configurer le délai
 * d'inactivité, car en pratique entrer le code à chaque fois est un peu
 * lourd »).
 *
 * - AiteIdentificationZeroTour : réglage à 0 (d'office) : rien ne change —
 *   le code à chaque table, ni nom ni cadenas sur le plan, 5 minutes ;
 * - AiteIdentificationGardeeTour : réglage à 2 minutes — une table puis une
 *   autre sans code (libre : le nombre de personnes seul), « Commandes »
 *   sans code, les 2 minutes sans activité verrouillent, le cadenas
 *   verrouille, un autre employé prend la main en touchant le nom, un chef
 *   de salle gardé retape un code pour annuler ce qui est parti, un manager
 *   gardé retape son code pour les espèces et le remboursement (ni prix ni
 *   Backend sans lui), un rechargement verrouille, un paiement commencé
 *   n'est pas interrompu.
 * Les vérifications côté serveur sont faites en Python après chaque tour
 * (test_tours.py, TestToursIdentification). */
import * as Chrome from "@point_of_sale/../tests/tours/utils/chrome_util";
import * as ProductScreen from "@point_of_sale/../tests/tours/utils/product_screen_util";
import * as PaymentScreen from "@point_of_sale/../tests/tours/utils/payment_screen_util";
import * as FloorScreen from "@pos_restaurant/../tests/tours/utils/floor_screen_util";
import * as Aite from "@aite_pos_restaurant/../tests/tours/aite_util";
import { registry } from "@web/core/registry";

/** Le plan avec `nom` gardé : son nom et le cadenas dans la phrase d'état,
 * sans code de visite. */
function planAvec(nom) {
    return [
        { content: "le plan est affiché", trigger: ".floor-screen .floor-map" },
        {
            content: `le nom de ${nom} sur le plan`,
            trigger: `.floor-screen .aite-plan-identifie .aite-plan-nom:contains("${nom}")`,
        },
        { content: "le cadenas sur le plan", trigger: ".floor-screen .aite-plan-identifie .aite-verrouiller" },
        Aite.verifier(
            `${nom} gardé, sans code de visite`,
            () => posmodel.cashier?.name === nom && posmodel.aiteGardee && !posmodel.aiteCodeVisite
        ),
    ];
}

/** Le plan verrouillé, sans nom ni cadenas. */
function planSansNom() {
    return [
        ...Aite.planVerrouille(),
        { content: "ni nom ni cadenas sur le plan", trigger: ".floor-screen:not(:has(.aite-plan-identifie))" },
    ];
}

/** Aucun pavé de code ouvert (la fenêtre des personnes peut l'être). */
function pasDeCode() {
    return Aite.verifier("aucun code demandé", () => !document.querySelector(".aite-code-pave"));
}

/** Toucher une table sans code : l'écran de commande, au nom de `nom`. */
function tableSansCode(table, nom) {
    return [
        FloorScreen.clickTable(table),
        ...Aite.ecranCommande(),
        pasDeCode(),
        Aite.identifie(nom),
    ];
}

function verrouiller() {
    return {
        content: "toucher le cadenas « Verrouiller » du plan",
        trigger: ".floor-screen .aite-verrouiller",
        run: "click",
    };
}

function toucherLeNom() {
    return {
        content: "toucher le nom sur le plan : un autre prend la main",
        trigger: ".floor-screen .aite-plan-nom",
        run: "click",
    };
}

registry.category("web_tour.tours").add("AiteIdentificationZeroTour", {
    steps: () =>
        [
            ...planSansNom(),
            Aite.verifier(
                "réglage à 0 : 5 minutes, rien de gardé",
                () =>
                    posmodel.idleTimeout[0].timeout === 300000 &&
                    posmodel.aiteMinutesGardees === 0 &&
                    !posmodel.aiteGarderIdentification
            ),
            FloorScreen.clickTable("5"),
            ...Aite.taperCode("1111"),
            ...Aite.personnes("4"),
            ...Aite.ecranCommande(),
            ProductScreen.clickDisplayedProduct("Coca-Cola"),
            Aite.jEnvoie(),
            ...planSansNom(),
            // La table suivante demande le code, comme avant.
            FloorScreen.clickTable("5"),
            Aite.popupCode(),
            Aite.retour(),
            ...planSansNom(),
        ].flat(),
});

registry.category("web_tour.tours").add("AiteIdentificationGardeeTour", {
    steps: () =>
        [
            // Démarrage : le plan verrouillé ; un seul délai, celui du réglage.
            ...planSansNom(),
            Aite.verifier(
                "un seul délai d'inactivité : 2 minutes",
                () =>
                    posmodel.idleTimeout.length === 1 &&
                    posmodel.idleTimeout[0].timeout === 120000 &&
                    posmodel.aiteMinutesGardees === 2
            ),
            // Le premier code : Awa ouvre la table 5.
            FloorScreen.clickTable("5"),
            ...Aite.taperCode("1111"),
            ...Aite.personnes("4"),
            ...Aite.ecranCommande(),
            ProductScreen.clickDisplayedProduct("Coca-Cola"),
            Aite.jEnvoie(),
            // Retour au plan : Awa reste identifiée, son nom et le cadenas.
            ...planAvec("Awa"),
            // Une table libre : le nombre de personnes seul, sans code.
            FloorScreen.clickTable("2"),
            ...Aite.popupPersonnes(Aite.titre("personnes", 2)),
            pasDeCode(),
            ...Aite.personnes("2"),
            ...Aite.ecranCommande(),
            Aite.identifie("Awa"),
            ProductScreen.clickDisplayedProduct("Water"),
            Aite.jEnvoie(),
            ...planAvec("Awa"),
            // Une table ouverte : directement, sans code.
            ...tableSansCode("5", "Awa"),
            Chrome.clickPlanButton(),
            ...planAvec("Awa"),
            // « Commandes » : sans code.
            Chrome.clickMenuButton(),
            Aite.entreeDuMenu("Orders"),
            { content: "la liste des commandes", trigger: ".pos .ticket-screen" },
            pasDeCode(),
            Aite.identifie("Awa"),
            Chrome.clickPlanButton(),
            ...planAvec("Awa"),
            // 2 minutes sans toucher l'écran : le plan, verrouillé ; le code
            // est redemandé.
            Aite.verifier(
                "2 minutes sans activité sur le plan",
                () => posmodel.idleTimeout[0].action() === false
            ),
            ...planSansNom(),
            FloorScreen.clickTable("5"),
            ...Aite.taperCode("1111"),
            ...Aite.ecranCommande(),
            Aite.verifier(
                "2 minutes sans activité sur l'écran de commande",
                () => posmodel.idleTimeout[0].action() === false
            ),
            ...planSansNom(),
            // Le cadenas : le code tout de suite.
            FloorScreen.clickTable("5"),
            ...Aite.taperCode("1111"),
            ...Aite.ecranCommande(),
            Chrome.clickPlanButton(),
            ...planAvec("Awa"),
            verrouiller(),
            ...planSansNom(),
            FloorScreen.clickTable("5"),
            Aite.popupCode(),
            Aite.retour(),
            ...planSansNom(),
            // Un autre employé prend la main en touchant le nom : Carine.
            FloorScreen.clickTable("5"),
            ...Aite.taperCode("1111"),
            ...Aite.ecranCommande(),
            Chrome.clickPlanButton(),
            ...planAvec("Awa"),
            toucherLeNom(),
            ...Aite.taperCode("3333"),
            Aite.identifie("Carine"),
            {
                content: "le nom de Carine sur le plan",
                trigger: '.floor-screen .aite-plan-nom:contains("Carine")',
            },
            // Prise de main sur le plan : Carine est gardée, son code oublié.
            ...planAvec("Carine"),
            // Elle continue sans code (la table d'Awa : une caissière y va).
            ...tableSansCode("5", "Carine"),
            Chrome.clickPlanButton(),
            ...planAvec("Carine"),
            // Les droits d'un serveur restent ceux d'un serveur : Awa reprend
            // la main ; gardée, elle n'encaisse toujours pas.
            toucherLeNom(),
            ...Aite.taperCode("1111"),
            Aite.identifie("Awa"),
            ...tableSansCode("5", "Awa"),
            Aite.verifier("Awa gardée n'encaisse pas", () => !posmodel.aitePeut("encaisser")),
            Chrome.clickPlanButton(),
            ...planAvec("Awa"),
            // Un chef de salle gardé : annuler ce qui est parti redemande un
            // code de responsable (son premier code ne sert plus).
            verrouiller(),
            FloorScreen.clickTable("5"),
            ...Aite.taperCode("4444"),
            ...Aite.ecranCommande(),
            Chrome.clickPlanButton(),
            ...planAvec("Paul"),
            ...tableSansCode("5", "Paul"),
            Aite.verifier(
                "Paul gardé : pas d'annulation sans code",
                () => !posmodel.aitePeut("annuler_envoye") && posmodel.aitePeutApresCode("annuler_envoye")
            ),
            {
                content: "la ligne Coca-Cola",
                trigger: '.order-container .orderline:has(.product-name:contains("Coca-Cola"))',
                run: "click",
            },
            ProductScreen.clickNumpad("⌫"),
            ProductScreen.clickNumpad("⌫"),
            ...Aite.popupAnnulation(Aite.titre("annulerProduit", "Coca-Cola", 5)),
            { content: "le code d'un chef de salle est demandé", trigger: ".modal .aite-annulation-popup .aite-code-pave" },
            Aite.retourAnnulation(),
            Aite.pasDePopupAnnulation(),
            Aite.quantiteDeLaLigne("Coca-Cola", 1),
            Chrome.clickPlanButton(),
            ...planAvec("Paul"),
            // Un manager qui prend la main par le nom sur le plan : gardé
            // aussitôt, sans son code ; la table suivante s'ouvre sans code,
            // mais aucun geste de responsable sans le retaper (avant, le plan
            // gardait ce code : la personne suivante avait ses droits).
            toucherLeNom(),
            ...Aite.taperCode("5555"),
            ...planAvec("Fanta"),
            Aite.verifier(
                "Fanta, prise de main sur le plan : aucun geste de responsable sans code",
                () =>
                    !posmodel.aitePeut("annuler_envoye") &&
                    !posmodel.aitePeut("especes") &&
                    !posmodel.aitePeut("rembourser") &&
                    !posmodel.aitePeut("fermer_caisse") &&
                    !posmodel.aitePeut("prix") &&
                    !posmodel.aitePeut("ardoise") &&
                    posmodel.employeeIsAdmin === false
            ),
            ...tableSansCode("5", "Fanta"),
            Aite.verifier(
                "Fanta, table touchée sans code : toujours gardée, sans droit en plus",
                () =>
                    posmodel.aiteGardee &&
                    !posmodel.aiteCodeVisite &&
                    !posmodel.aitePeut("annuler_envoye") &&
                    posmodel.aitePeutApresCode("annuler_envoye")
            ),
            {
                content: "la ligne Coca-Cola",
                trigger: '.order-container .orderline:has(.product-name:contains("Coca-Cola"))',
                run: "click",
            },
            ProductScreen.clickNumpad("⌫"),
            ProductScreen.clickNumpad("⌫"),
            ...Aite.popupAnnulation(Aite.titre("annulerProduit", "Coca-Cola", 5)),
            { content: "annuler ce qui est parti redemande un code", trigger: ".modal .aite-annulation-popup .aite-code-pave" },
            Aite.retourAnnulation(),
            Aite.pasDePopupAnnulation(),
            Aite.quantiteDeLaLigne("Coca-Cola", 1),
            Chrome.clickPlanButton(),
            ...planAvec("Fanta"),
            // Un manager gardé : ni prix, ni Backend ; les espèces et le
            // remboursement redemandent son code.
            verrouiller(),
            FloorScreen.clickTable("5"),
            ...Aite.taperCode("5555"),
            ...Aite.ecranCommande(),
            Aite.verifier("Fanta, au premier code : manager", () => posmodel.employeeIsAdmin === true),
            Chrome.clickPlanButton(),
            ...planAvec("Fanta"),
            Aite.verifier(
                "Fanta gardée : ni prix, ni Backend, ni ardoise sans code",
                () =>
                    posmodel.employeeIsAdmin === false &&
                    posmodel.cashierHasPriceControlRights() === false &&
                    !posmodel.aitePeut("ardoise") &&
                    posmodel.aitePeutApresCode("ardoise")
            ),
            Chrome.clickMenuButton(),
            Aite.entreeAite("Entrée ou sortie d'espèces"),
            Aite.titreDeLaFenetre(Aite.titre("especes")),
            Aite.popupCode(),
            Aite.retour(),
            ...planAvec("Fanta"),
            ...tableSansCode("5", "Fanta"),
            Aite.ouvrirActions(),
            Aite.remboursement(true),
            {
                content: "« Remboursement »",
                trigger: ".modal .control-buttons-modal button:has(.fa-undo)",
                run: "click",
            },
            Aite.titreDeLaFenetre(Aite.titre("rembourser")),
            Aite.popupCode(),
            Aite.retour(),
            Aite.pasDeNotification("R16"),
            {
                content: "fermer « Actions » s'il est resté ouvert",
                trigger: "body",
                run: () =>
                    document
                        .querySelector(".modal .control-buttons-modal")
                        ?.closest(".modal")
                        ?.querySelector(".btn-close")
                        ?.click(),
            },
            Aite.ecranCommande()[0],
            Chrome.clickPlanButton(),
            ...planAvec("Fanta"),
            // Un rechargement de la page verrouille toujours.
            Aite.rechargement({
                content: "recharger la caisse",
                trigger: "body",
                run: () => window.location.reload(),
            }),
            ...planSansNom(),
            // Un paiement commencé n'est pas interrompu par les 2 minutes.
            FloorScreen.clickTable("5"),
            ...Aite.taperCode("3333"),
            ...Aite.ecranCommande(),
            Aite.jEncaisse(),
            PaymentScreen.isShown(),
            PaymentScreen.clickPaymentMethod("Cash"),
            Aite.verifier(
                "2 minutes sans activité, paiement commencé : rien",
                () =>
                    posmodel.idleTimeout[0].action() === false &&
                    posmodel.mainScreen.component?.name === "PaymentScreen" &&
                    posmodel.cashier?.name === "Carine"
            ),
            PaymentScreen.isShown(),
        ].flat(),
});

/** Le manager gardé à l'écran de paiement : le mode réservé (« payer plus
 * tard ») est proposé, et le toucher redemande son code ; le code tapé, la
 * ligne de paiement est ajoutée. */
registry.category("web_tour.tours").add("AiteIdentificationArdoiseTour", {
    steps: () =>
        [
            FloorScreen.clickTable("5"),
            ...Aite.taperCode("5555"),
            ...Aite.personnes("4"),
            ...Aite.ecranCommande(),
            ProductScreen.clickDisplayedProduct("Coca-Cola"),
            Aite.jEnvoie(),
            ...planAvec("Fanta"),
            ...tableSansCode("5", "Fanta"),
            Aite.jEncaisse(),
            PaymentScreen.isShown(),
            Aite.verifier("Fanta gardée : l'ardoise demande le code", () => !posmodel.aitePeut("ardoise")),
            {
                content: "le mode réservé est proposé",
                trigger: ".payment-screen .paymentmethod:contains('Compte client')",
                run: "click",
            },
            Aite.titreDeLaFenetre(Aite.titre("ardoise")),
            ...Aite.taperCode("5555"),
            Aite.verifier(
                "le code retapé : la ligne « Compte client », Fanta avec son code",
                () =>
                    posmodel.get_order().payment_ids.some(
                        (p) => p.payment_method_id.name === "Compte client"
                    ) && posmodel.aitePeut("ardoise") && !posmodel.aiteGardee
            ),
        ].flat(),
});

/** « Mettre sur ardoise » (aite_pos_credit, installé avec Le Messager) : le
 * manager gardé voit toujours le bouton, et le toucher redemande son code
 * (avant 18.0.1.0.24, le bouton disparaissait jusqu'au code suivant). Joué
 * par aite_resto_messager (tests/test_identification.py), qui installe
 * aite_pos_credit. */
registry.category("web_tour.tours").add("AiteIdentificationBoutonArdoiseTour", {
    steps: () =>
        [
            FloorScreen.clickTable("5"),
            ...Aite.taperCode("5555"),
            ...Aite.personnes("4"),
            ...Aite.ecranCommande(),
            ProductScreen.clickDisplayedProduct("Coca-Cola"),
            Aite.jEnvoie(),
            ...planAvec("Fanta"),
            ...tableSansCode("5", "Fanta"),
            Aite.jEncaisse(),
            PaymentScreen.isShown(),
            Aite.verifier("Fanta gardée : l'ardoise demande le code", () => !posmodel.aitePeut("ardoise")),
            {
                content: "« Mettre sur ardoise » est proposé au manager gardé",
                trigger: ".payment-screen .aite-credit-btn",
                run: "click",
            },
            Aite.titreDeLaFenetre(Aite.titre("ardoise")),
            ...Aite.taperCode("5555"),
            Aite.verifier(
                "le code retapé : Fanta avec son code",
                () => posmodel.aitePeut("ardoise") && !posmodel.aiteGardee
            ),
        ].flat(),
});
