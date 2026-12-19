/* global posmodel */
/** La société en tête du ticket (18.0.1.0.22 ; demande du Messager du
 * 19/12/2026 : son NIU et son registre du commerce sur le ticket, pas de
 * logo). Valeurs FICTIVES, posées par le test (test_tours.py,
 * TestToursTicketSociete).
 *
 * - AiteTicketSocieteTour : société au Cameroun, N° TVA et registre du
 *   commerce remplis, logo d'exemple d'Odoo : l'addition imprime « NIU : … »
 *   (et plus « N° TVA »), « RC : … », et pas de logo ;
 * - AiteTicketVraiLogoTour : un vrai logo, ni numéro ni registre : le logo
 *   s'imprime comme avant, ni « NIU » ni « RC ». */
import * as ProductScreen from "@point_of_sale/../tests/tours/utils/product_screen_util";
import * as FloorScreen from "@pos_restaurant/../tests/tours/utils/floor_screen_util";
import * as Aite from "@aite_pos_restaurant/../tests/tours/aite_util";
import { registry } from "@web/core/registry";

const ESP = "\u00a0";

function normal(texte) {
    return (texte || "").replace(/\s+/g, " ").trim();
}

function ouvrirLaTable5() {
    return [
        ...Aite.planVerrouille(),
        FloorScreen.clickTable("5"),
        ...Aite.taperCode("1111"),
        ...Aite.personnes(2),
        ...Aite.ecranCommande(),
        ProductScreen.clickDisplayedProduct("Coca-Cola"),
    ];
}

/** L'addition de la table, imprimée par une imprimante de tickets simulée
 * qui garde le rendu (le même en-tête que le ticket final). */
function imprimerLAddition() {
    return [
        Aite.verifier("une imprimante de tickets simulée", () => {
            window.aiteTicketsHtml = [];
            posmodel.hardwareProxy.printer = {
                printReceipt: async (el) => {
                    window.aiteTicketsHtml.push(el.outerHTML);
                    return { successful: true };
                },
            };
            return true;
        }),
        {
            content: "imprimer l'addition",
            trigger: "body",
            async run() {
                await posmodel.printReceipt({ order: posmodel.get_order() });
            },
        },
    ];
}

/** L'en-tête du ticket imprimé : `presents` et aucun de `absents` dans son
 * texte ; `logo` : l'image du logo est là, ou non. */
function enTete(presents, absents, logo) {
    return Aite.verifier(`en-tête du ticket (logo : ${logo})`, () => {
        const tickets = window.aiteTicketsHtml || [];
        if (tickets.length !== 1) {
            return `${tickets.length} ticket(s)`;
        }
        const racine = document.createElement("div");
        racine.innerHTML = tickets[0];
        const contact = racine.querySelector(".pos-receipt-contact");
        const texte = normal(contact?.textContent);
        // L'espace insécable avant « : » (ESP) est gardée dans le ticket ;
        // `normal` la ramène, comme toute espace, à une espace simple.
        if (!contact?.textContent.includes(`NIU${ESP}:`) && presents.some((m) => m.startsWith("NIU"))) {
            return `pas d'espace insécable dans « NIU : » : ${texte}`;
        }
        for (const morceau of presents.map(normal)) {
            if (!texte.includes(morceau)) {
                return `« ${morceau} » absent : ${texte}`;
            }
        }
        for (const morceau of absents) {
            if (texte.includes(morceau)) {
                return `« ${morceau} » présent : ${texte}`;
            }
        }
        const image = racine.querySelector("img.pos-receipt-logo");
        return Boolean(image) === logo || `logo ${image ? "imprimé" : "absent"}`;
    });
}

function plusDImprimante() {
    return Aite.verifier("plus d'imprimante de tickets", () => {
        posmodel.hardwareProxy.printer = null;
        return true;
    });
}

registry.category("web_tour.tours").add("AiteTicketSocieteTour", {
    steps: () =>
        [
            ...ouvrirLaTable5(),
            ...imprimerLAddition(),
            enTete(
                [
                    "Société Fictive Essai",
                    `NIU${ESP}: M000000000000X`,
                    `RC${ESP}: RC/TEST/2026/B/0001`,
                ],
                ["TVA", "Tax ID"],
                false
            ),
            plusDImprimante(),
        ].flat(),
});

registry.category("web_tour.tours").add("AiteTicketVraiLogoTour", {
    steps: () =>
        [
            ...ouvrirLaTable5(),
            ...imprimerLAddition(),
            enTete(["Société Fictive Essai"], ["NIU", "RC", "TVA"], true),
            plusDImprimante(),
        ].flat(),
});
