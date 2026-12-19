/* global posmodel */
/** Une salle qui ne demande pas le nombre de personnes (demande du Messager
 * du 19/12/2026 : « Les tables à emporter doivent-elles demander le nombre de
 * personnes ? Non c'est pas nécessaire. »). AiteSansPersonnesTour : « Second
 * Floor » (tables 1, 3, 6 et 7) a la case « Demander le nombre de personnes »
 * décochée ; « Main Floor » (5, 4, 2) l'a cochée.
 *
 * - table 3 touchée sur le plan : le code seul, pas d'étape « personnes » ;
 *   l'addition est ouverte à 1 personne, enregistrée aussitôt, sans bouton
 *   « 1 personne » sur l'écran de commande ;
 * - table 1 par le sélecteur « Table » (numéro tapé) : rien n'est demandé ;
 * - table 5 par le sélecteur : l'étape « personnes », comme avant ;
 * - la part « 5B » portée sur la table libre 6 : rien n'est demandé ;
 * - table 4 touchée sur le plan : le code, puis l'étape « personnes » ;
 * - l'en-tête du ticket d'Odoo : pas d'« Invités » pour la table 3, le
 *   nombre pour la table 4 ;
 * - la table 4 (3 personnes) déplacée sur la table libre 7 (« Second
 *   Floor ») : elle garde ses 3 personnes, et le bouton « 3 personnes » est
 *   là pour corriger ; ramenée à 1, le bouton disparaît.
 * Les vérifications côté serveur sont faites en Python après le tour
 * (test_tours.py, TestToursSansPersonnes). */
import * as Chrome from "@point_of_sale/../tests/tours/utils/chrome_util";
import * as Dialog from "@point_of_sale/../tests/tours/utils/dialog_util";
import * as ProductScreen from "@point_of_sale/../tests/tours/utils/product_screen_util";
import * as NumberPopup from "@point_of_sale/../tests/tours/utils/number_popup_util";
import * as FloorScreen from "@pos_restaurant/../tests/tours/utils/floor_screen_util";
import * as SplitBillScreen from "@pos_restaurant/../tests/tours/utils/split_bill_screen_util";
import * as Aite from "@aite_pos_restaurant/../tests/tours/aite_util";
import { registry } from "@web/core/registry";

function tableDuSelecteur(numero) {
    return [Aite.boutonTable(), ...NumberPopup.enterValue(numero), Dialog.confirm()];
}

/** L'addition affichée est celle de la table `numero`, à `personnes`
 * personnes, enregistrée sur le serveur. */
function tableOuverte(numero, personnes) {
    return Aite.verifier(`table ${numero} ouverte à ${personnes}`, () => {
        const order = posmodel.get_order();
        return (
            (order?.table_id?.table_number === numero &&
                order.customer_count === personnes &&
                typeof order.id === "number") ||
            JSON.stringify({
                table: order?.table_id?.table_number,
                personnes: order?.customer_count,
                id: order?.id,
            })
        );
    });
}

/** Le nombre de personnes de l'en-tête du ticket d'Odoo (« Invités ») pour
 * l'addition affichée. */
function invitesDuTicket(attendu) {
    return Aite.verifier(`en-tête du ticket : ${attendu} invité(s)`, () => {
        const order = posmodel.get_order();
        const entete = posmodel.getReceiptHeaderData(order);
        return entete.customer_count === attendu || JSON.stringify(entete.customer_count);
    });
}

function pasDeBoutonPersonnes() {
    return {
        content: "pas de bouton des personnes",
        trigger: ".product-screen .control-buttons:not(:has(.aite-personnes-btn))",
    };
}

registry.category("web_tour.tours").add("AiteSansPersonnesTour", {
    steps: () =>
        [
            ...Aite.planVerrouille(),
            // Table 3 (« Second Floor ») : le code, rien d'autre.
            FloorScreen.clickFloor("Second Floor"),
            FloorScreen.clickTable("3"),
            ...Aite.taperCode("1111"),
            Aite.pasDePopupPersonnes(),
            ...Aite.ecranCommande(),
            Aite.pasDePopupPersonnes(),
            Aite.identifie("Awa"),
            tableOuverte(3, 1),
            pasDeBoutonPersonnes(),
            invitesDuTicket(0),
            Aite.etatCommande("Table 3 · ouverte par Awa"),
            // Retour au plan : la table est occupée, sans produit.
            Chrome.clickPlanButton(),
            ...Aite.planVerrouille(),
            FloorScreen.clickFloor("Second Floor"),
            Aite.tableOccupee("3"),
            // Rouverte : le code seulement, comme toute table occupée.
            FloorScreen.clickTable("3"),
            ...Aite.taperCode("1111"),
            ...Aite.ecranCommande(),
            Aite.pasDePopupPersonnes(),
            tableOuverte(3, 1),
            // Le sélecteur « Table », numéro 1 (« Second Floor ») : rien n'est demandé.
            ...tableDuSelecteur("1"),
            Aite.pasDePopupPersonnes(),
            ...Aite.ecranCommande(),
            Aite.pasDePopupPersonnes(),
            tableOuverte(1, 1),
            pasDeBoutonPersonnes(),
            // Le sélecteur, numéro 5 (« Main Floor ») : l'étape « personnes ».
            ...tableDuSelecteur("5"),
            ...Aite.popupPersonnes(Aite.titre("personnes", 5)),
            ...Aite.personnes("2"),
            ...Aite.ecranCommande(),
            tableOuverte(5, 2),
            Aite.boutonPersonnes("2 personnes"),
            // La part « 5B » portée sur la table libre 6 (« Second Floor ») :
            // aucune étape, 1 personne.
            ProductScreen.clickDisplayedProduct("Coca-Cola"),
            ProductScreen.clickDisplayedProduct("Water"),
            Aite.ouvrirActions(),
            {
                content: "« Diviser l'addition »",
                trigger: ".modal .control-buttons-modal button:has(.fa-files-o):contains('Diviser l')",
                run: "click",
            },
            { content: "l'écran de division", trigger: ".splitbill-screen" },
            SplitBillScreen.clickOrderline("Water"),
            ...SplitBillScreen.clickPay(),
            ...Aite.ecranCommande(),
            Aite.verifier("la part 5B, à 0 personne", () => {
                const order = posmodel.get_order();
                return (
                    (order?.getFloatingOrderName?.() === "5B" && order.customer_count === 0) ||
                    JSON.stringify({
                        nom: order?.getFloatingOrderName?.(),
                        personnes: order?.customer_count,
                    })
                );
            }),
            ...Aite.deplacer(),
            FloorScreen.clickFloor("Second Floor"),
            FloorScreen.clickTable("6"),
            Aite.pasDePopupPersonnes(),
            ...Aite.ecranCommande(),
            Aite.pasDePopupPersonnes(),
            tableOuverte(6, 1),
            pasDeBoutonPersonnes(),
            // Table 4 (« Main Floor ») touchée sur le plan : le code, puis
            // l'étape « personnes », toujours.
            Chrome.clickPlanButton(),
            ...Aite.planVerrouille(),
            FloorScreen.clickFloor("Main Floor"),
            FloorScreen.clickTable("4"),
            ...Aite.taperCode("1111"),
            ...Aite.popupPersonnes(Aite.titre("personnes", 4)),
            ...Aite.personnes("3"),
            ...Aite.ecranCommande(),
            tableOuverte(4, 3),
            Aite.boutonPersonnes("3 personnes"),
            invitesDuTicket(3),
            // La table 4 déplacée sur la table libre 7 (« Second Floor ») :
            // elle garde ses 3 personnes, sans question ; le bouton est là
            // pour corriger, et disparaît une fois ramenée à 1.
            ProductScreen.clickDisplayedProduct("Coca-Cola"),
            ...Aite.deplacer(),
            FloorScreen.clickFloor("Second Floor"),
            FloorScreen.clickTable("7"),
            Aite.pasDePopupPersonnes(),
            ...Aite.ecranCommande(),
            tableOuverte(7, 3),
            Aite.boutonPersonnes("3 personnes"),
            invitesDuTicket(0),
            Aite.toucherBoutonPersonnes(),
            ...Aite.popupPersonnes(Aite.titre("personnes", 7)),
            ...Aite.personnes("1"),
            ...Aite.ecranCommande(),
            tableOuverte(7, 1),
            pasDeBoutonPersonnes(),
            Chrome.clickPlanButton(),
            ...Aite.planVerrouille(),
        ].flat(),
});
