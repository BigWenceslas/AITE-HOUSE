/* global posmodel, luxon */
/** Une couleur par envoi (demande du Messager du 19/12/2026 : « Il faut
 * aussi séparer les couleurs. Quand je clique sur J'envoie, la couleur change
 * à chaque fois, pour qu'on sache qu'il y a une nouvelle commande » ; sur le
 * plan des tables, une couleur par envoi). Joués avec le réglage « Une couleur
 * par envoi » coché et « Plusieurs groupes sur une même table » coché ; les
 * vérifications côté serveur sont faites en Python (test_tours.py,
 * TestToursCouleurEnvoi). Le réglage décoché (rien ne change) est vérifié
 * par AiteCouleursTour (Aite.couleurDeLaTable : aucune couleur d'envoi, le
 * vert et l'orange d'avant).
 *
 * - AiteCouleurEnvoiTour : la légende ; la table 5 ouverte sans envoi
 *   (blanche, contour en tirets) ; 1er envoi → couleur 1 ; un ajout et le 2e
 *   envoi → couleur 2 ; le délai atteint : cadre noir et durée en blanc sur
 *   noir, la couleur reste ; un produit parti annulé (bon d'annulation seul)
 *   → couleur inchangée ; la table rouverte puis quittée → inchangée ; un
 *   second groupe « 5B » envoie → couleur 3 pour la table ; l'addition de la
 *   table déplacée sur la table 4 libre → la 4 garde sa couleur 2, la 5 (où
 *   reste « 5B ») a la 3.
 * - AiteCouleurEnvoiAutrePosteTour : une autre tablette (la caisse chargée de
 *   nouveau, rien en mémoire) : les mêmes couleurs, lues sur le serveur ;
 *   paiement de la table 4 puis du groupe 5B → gris.
 * - AiteCouleurEnvoiR29Tour (Odoo qui contrôle la date des envois) : un
 *   autre poste vient d'envoyer, « J'envoie » ne fait rien partir (R29) : la
 *   couleur ne change pas ; le nouvel essai part : couleur suivante, une
 *   fois. */
import * as ProductScreen from "@point_of_sale/../tests/tours/utils/product_screen_util";
import * as PaymentScreen from "@point_of_sale/../tests/tours/utils/payment_screen_util";
import * as Chrome from "@point_of_sale/../tests/tours/utils/chrome_util";
import * as Dialog from "@point_of_sale/../tests/tours/utils/dialog_util";
import * as FloorScreen from "@pos_restaurant/../tests/tours/utils/floor_screen_util";
import * as Aite from "@aite_pos_restaurant/../tests/tours/aite_util";
import { registry } from "@web/core/registry";

/** Les fonds attendus (restaurant.scss), comme le navigateur les rend. */
const FONDS = {
    0: "rgb(255, 255, 255)",
    1: "rgb(0, 114, 178)",
    2: "rgb(204, 121, 167)",
    3: "rgb(240, 228, 66)",
    4: "rgb(0, 158, 115)",
    5: "rgb(213, 94, 0)",
    6: "rgb(86, 180, 233)",
};
const GRIS = "rgba(0, 0, 0, 0.125)";

function tableDuPlan(numero) {
    return [...document.querySelectorAll(".floor-screen .floor-map .table")].find(
        (el) => el.querySelector(".label")?.textContent.trim() === String(numero)
    );
}

/** La table `numero` porte la couleur d'envoi `attendu` (0 à 6), ou est
 * libre (`null` : grise, sans couleur d'envoi) ; le numéro de la table, lu
 * dans la caisse, est `numeroAttendu` s'il est donné. */
function couleur(numero, attendu, numeroAttendu = null) {
    return Aite.verifier(`la table ${numero} : couleur d'envoi ${attendu}`, () => {
        const el = tableDuPlan(numero);
        if (!el) {
            return "table absente du plan";
        }
        const style = getComputedStyle(el);
        const lu = {
            envoi: el.dataset.aiteEnvoi,
            alerte: el.dataset.aiteAlerte,
            fond: style.backgroundColor,
            tirets: style.borderTopStyle,
        };
        if (attendu === null) {
            return (lu.envoi === undefined && lu.alerte === "libre" && lu.fond === GRIS) ||
                JSON.stringify(lu);
        }
        if (lu.envoi !== String(attendu) || lu.fond !== FONDS[attendu] || lu.alerte === "libre") {
            return JSON.stringify(lu);
        }
        if ((attendu === 0) !== (lu.tirets === "dashed")) {
            return `contour ${lu.tirets}`;
        }
        if (numeroAttendu !== null) {
            const table = posmodel.models["restaurant.table"].find(
                (t) => String(t.table_number) === String(numero)
            );
            const n = posmodel.aiteNumeroEnvoiDeLaTable(table);
            return n === numeroAttendu || `numéro d'envoi ${n}`;
        }
        return true;
    });
}

/** Le délai de la caisse atteint (`oui`) ou pas : le cadre noir dans la
 * table, la durée en blanc sur noir. */
function cadreDuDelai(numero, oui) {
    return Aite.verifier(`la table ${numero} ${oui ? "a" : "n'a pas"} le cadre du délai`, () => {
        const el = tableDuPlan(numero);
        const ombre = el ? getComputedStyle(el).boxShadow : "";
        const duree = el?.querySelector(".aite-duree");
        const fondDuree = duree ? getComputedStyle(duree).backgroundColor : "";
        const lu = { alerte: el?.dataset.aiteAlerte, ombre, fondDuree };
        if (oui) {
            return (lu.alerte === "orange" && ombre.includes("inset") &&
                fondDuree === "rgb(0, 0, 0)") || JSON.stringify(lu);
        }
        return (lu.alerte !== "orange" && !ombre.includes("inset")) || JSON.stringify(lu);
    });
}

function ouvrir(table, code, personnes = null) {
    return [
        FloorScreen.clickTable(table),
        ...Aite.taperCode(code),
        ...(personnes ? Aite.personnes(personnes) : []),
        ...Aite.ecranCommande(),
    ];
}

function envoyer(...produits) {
    return [
        ...produits.map((produit) => ProductScreen.clickDisplayedProduct(produit)),
        Aite.jEnvoie(),
        ...Aite.planVerrouille(),
    ];
}

/** Toucher la ligne du produit `nom` sur l'addition. */
function choisirLaLigne(nom) {
    return [
        {
            content: `toucher la ligne ${nom}`,
            trigger: `.order-container .orderline:has(.product-name:contains("${nom}"))`,
            run: "click",
        },
        Aite.verifier(`la ligne ${nom} est choisie`, () => {
            const ligne = posmodel.get_order()?.get_selected_orderline();
            return ligne?.get_product().name === nom || ligne?.get_product().name;
        }),
    ];
}

/** L'horloge de la tablette rendue à l'heure. */
function horlogeALHeure() {
    return {
        content: "l'horloge de la tablette revient à l'heure",
        trigger: "body",
        run() {
            const { DateTime } = luxon;
            DateTime.now = () => DateTime.fromMillis(Date.now());
            posmodel.aiteTic();
        },
    };
}

function delai(ecart) {
    return () => posmodel.config.aite_delai_alerte + ecart;
}

registry.category("web_tour.tours").add("AiteCouleurEnvoiTour", {
    steps: () =>
        [
            ...Aite.planVerrouille(),
            Aite.legende(),
            {
                content: "la légende montre les six couleurs, numérotées",
                trigger:
                    ".aite-legende .aite-legende-couleurs .aite-pastille-envoi-6:contains(6)",
            },
            couleur("5", null),
            // Ouverte, rien d'envoyé : blanche, contour en tirets.
            ...ouvrir("5", "1111", "2"),
            Chrome.clickPlanButton(),
            ...Aite.planVerrouille(),
            couleur("5", 0, 0),
            Aite.dureeDeLaTable("5", Aite.texte("duree", 0)),
            // 1er envoi : couleur 1.
            ...ouvrir("5", "1111"),
            ...envoyer("Coca-Cola", "Coca-Cola"),
            couleur("5", 1, 1),
            // Un ajout et le 2e envoi : couleur 2.
            ...ouvrir("5", "1111"),
            ...envoyer("Water"),
            couleur("5", 2, 2),
            cadreDuDelai("5", false),
            // Le délai atteint : la couleur reste, le cadre noir et la durée en
            // blanc sur noir le disent ; la durée est toujours écrite.
            Aite.avancerLHorloge("5", delai(1)),
            couleur("5", 2, 2),
            cadreDuDelai("5", true),
            Aite.dureeDeLaTable("5", () => Aite.texte("duree", delai(1)())()),
            horlogeALHeure(),
            cadreDuDelai("5", false),
            // Un Coca-Cola parti annulé (code de Paul) : le bon d'annulation
            // part seul, la couleur ne change pas.
            ...ouvrir("5", "1111"),
            ...choisirLaLigne("Coca-Cola"),
            ProductScreen.clickNumpad("⌫"),
            ProductScreen.clickNumpad("⌫"),
            ...Aite.popupAnnulation(),
            ...Aite.combien("1", ["1", "2"]),
            ...Aite.codeAnnulation("4444"),
            ...Aite.motif(0),
            Aite.pasDePopupAnnulation(),
            Aite.quantiteDeLaLigne("Coca-Cola", 1),
            Chrome.clickPlanButton(),
            ...Aite.planVerrouille(),
            couleur("5", 2, 2),
            // La table rouverte et quittée sans rien de nouveau : la couleur
            // ne change pas.
            ...ouvrir("5", "1111"),
            Chrome.clickPlanButton(),
            ...Aite.planVerrouille(),
            couleur("5", 2, 2),
            // Un second groupe « 5B » envoie : la table prend la couleur 3.
            ...ouvrir("5", "1111"),
            Aite.ouvrirActions(),
            {
                content: "« Nouveau groupe à cette table »",
                trigger: ".modal .control-buttons-modal .aite-nouveau-groupe-btn",
                run: "click",
            },
            ...Aite.ecranCommande(),
            ...envoyer("Minute Maid"),
            couleur("5", 3, 3),
            // L'addition « 5 » déplacée sur la table 4 libre : elle y garde
            // sa couleur (2) ; la table 5 garde celle de « 5B » (3).
            FloorScreen.clickTable("5"),
            ...Aite.taperCode("1111"),
            {
                content: "« quel groupe ? » : l'addition 5",
                trigger: '.modal:not(.o_inactive_modal) .aite-groupes-popup [data-aite-groupe="5"]',
                run: "click",
            },
            ...Aite.ecranCommande(),
            ...Aite.deplacer(),
            FloorScreen.clickTable("4"),
            ...Aite.ecranCommande(),
            Chrome.clickPlanButton(),
            ...Aite.planVerrouille(),
            couleur("4", 2, 2),
            couleur("5", 3, 3),
            couleur("2", null),
        ].flat(),
});

registry.category("web_tour.tours").add("AiteCouleurEnvoiAutrePosteTour", {
    steps: () =>
        [
            ...Aite.planVerrouille(),
            // Une autre tablette : la caisse vient d'être chargée, tout est
            // lu sur le serveur.
            couleur("4", 2, 2),
            couleur("5", 3, 3),
            Aite.legende(),
            // Payée : grise.
            ...ouvrir("4", "3333"),
            Aite.jEncaisse(),
            PaymentScreen.isShown(),
            PaymentScreen.clickPaymentMethod("Cash"),
            PaymentScreen.clickValidate(),
            ...Aite.planVerrouille(),
            couleur("4", null),
            couleur("5", 3, 3),
            ...ouvrir("5", "3333"),
            Aite.jEncaisse(),
            PaymentScreen.isShown(),
            PaymentScreen.clickPaymentMethod("Cash"),
            PaymentScreen.clickValidate(),
            ...Aite.planVerrouille(),
            couleur("5", null),
        ].flat(),
});

registry.category("web_tour.tours").add("AiteCouleurEnvoiR29Tour", {
    steps: () =>
        [
            ...Aite.planVerrouille(),
            ...ouvrir("5", "1111", "2"),
            ...envoyer("Coca-Cola"),
            couleur("5", 1, 1),
            ...ouvrir("5", "1111"),
            ProductScreen.clickDisplayedProduct("Water"),
            {
                // Un autre poste vient d'envoyer sur la table 5 (même
                // préparation, datée après : deux postes ne peuvent pas être
                // joués par un tour).
                content: "un autre poste envoie sur la table 5",
                trigger: "body",
                async run() {
                    const addition = posmodel.get_order();
                    const lu = await posmodel.data.call("pos.order", "get_preparation_change", [
                        addition.id,
                    ]);
                    const envoi = JSON.parse(lu.last_order_preparation_change || "{}");
                    const date = luxon.DateTime.fromSQL(envoi.metadata.serverDate, { zone: "utc" });
                    envoi.metadata.serverDate = date
                        .plus({ seconds: 1 })
                        .toFormat("yyyy-MM-dd HH:mm:ss");
                    await posmodel.data.call("pos.order", "write", [
                        [addition.id],
                        { last_order_preparation_change: JSON.stringify(envoi) },
                    ]);
                },
            },
            Aite.jEnvoie(),
            Dialog.confirm(),
            Aite.notificationDanger("R29"),
            ...Aite.ecranCommande(),
            Chrome.clickPlanButton(),
            ...Aite.planVerrouille(),
            couleur("5", 1, 1),
            // Le nouvel essai (l'autre poste est passé depuis plus d'une
            // seconde) : Water part, couleur 2, une fois.
            {
                content: "attendre 2,5 s",
                trigger: "body",
                async run() {
                    await new Promise((r) => setTimeout(r, 2500));
                },
            },
            ...ouvrir("5", "1111"),
            Aite.jEnvoie(),
            ...Aite.planVerrouille(),
            couleur("5", 2, 2),
        ].flat(),
});
