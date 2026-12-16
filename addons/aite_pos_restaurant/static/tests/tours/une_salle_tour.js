/* global posmodel */
/** 18.0.1.0.17 — « le plus simple possible pour les serveurs » (demande du
 * Messager, salle de 81 tables). AiteUneSalleTour, sur une caisse qui n'a
 * qu'une salle :
 * - la rangée du bouton « Salle » est masquée, sa place revient au plan ;
 * - le numéro de chaque table est gros, la légende tient sur une ligne ;
 * - la liste des petits écrans (téléphone, tablette en portrait) est faite de
 *   cartes compactes ;
 * - le bouton « Table » de la barre s'appelle « Table », la fenêtre du numéro
 *   propose « Ouvrir » et « Retour » ;
 * - « J'envoie » reste écrit sur le bouton quand la commande touche plus de
 *   deux familles, avec un seul compteur (le nombre d'articles).
 * AiteDeuxSallesTour : avec deux salles, la rangée des salles est là. */
import * as Dialog from "@point_of_sale/../tests/tours/utils/dialog_util";
import * as ProductScreen from "@point_of_sale/../tests/tours/utils/product_screen_util";
import * as NumberPopup from "@point_of_sale/../tests/tours/utils/number_popup_util";
import * as Aite from "@aite_pos_restaurant/../tests/tours/aite_util";
import { registry } from "@web/core/registry";

const RANGEE = ".floor-screen .floor-selector";
const net = (texte) => (texte || "").replace(/\s+/g, " ").trim();

function rangeeDesSalles(visible) {
    return Aite.verifier(`la rangée du bouton « Salle » ${visible ? "est là" : "est masquée"}`, () => {
        const rangee = document.querySelector(RANGEE)?.parentElement;
        if (!rangee) {
            return "rangée introuvable";
        }
        const affichee = getComputedStyle(rangee).display !== "none";
        return affichee === visible || `display: ${getComputedStyle(rangee).display}`;
    });
}

registry.category("web_tour.tours").add("AiteUneSalleTour", {
    steps: () =>
        [
            ...Aite.planVerrouille(),
            rangeeDesSalles(false),
            Aite.verifier("le plan commence juste sous la phrase d'état", () => {
                const etat = document.querySelector(".floor-screen .aite-plan-etat");
                const plan = document.querySelector(".floor-screen .floor-map");
                const ecart = plan.getBoundingClientRect().top - etat.getBoundingClientRect().bottom;
                return Math.abs(ecart) < 2 || `écart de ${ecart} px`;
            }),
            Aite.verifier("le numéro des tables est gros", () => {
                const numero = document.querySelector(".floor-map .table .label");
                const taille = parseFloat(getComputedStyle(numero).fontSize);
                return taille >= 26 || `${taille} px`;
            }),
            Aite.legende(),
            Aite.verifier("la légende tient sur une ligne", () => {
                const hauts = [...document.querySelectorAll(".aite-legende .aite-legende-partie")].map(
                    (partie) => Math.round(partie.getBoundingClientRect().top)
                );
                return (hauts.length === 4 && new Set(hauts).size === 1) || JSON.stringify(hauts);
            }),
            // Petit écran : Odoo remplace le plan par une liste de cartes.
            {
                content: "la liste des petits écrans",
                trigger: "body",
                run: () => {
                    posmodel.floorPlanStyle = "kanban";
                },
            },
            { content: "la liste est affichée", trigger: ".floor-screen .floor-kanban .table" },
            Aite.verifier("les cartes de la liste sont compactes", () => {
                const carte = document.querySelector(".floor-screen .floor-kanban .table");
                const hauteur = carte.getBoundingClientRect().height;
                const largeur = carte.getBoundingClientRect().width;
                return (hauteur >= 60 && hauteur <= 80 && largeur >= 60) || `${largeur} × ${hauteur}`;
            }),
            {
                content: "retour au plan",
                trigger: "body",
                run: () => {
                    posmodel.floorPlanStyle = "default";
                },
            },
            { content: "le plan est affiché", trigger: ".floor-screen:not(:has(.floor-kanban)) .table" },
            // Le bouton « Table » de la barre et la fenêtre du numéro.
            Aite.verifier("le bouton de la barre s'appelle « Table »", () => {
                const texte = net(document.querySelector(".pos-leftheader .table-free-order-label")?.textContent);
                return texte === "Table" || texte;
            }),
            Aite.boutonTable(),
            ...NumberPopup.enterValue("4"),
            Aite.verifier("« Ouvrir » et « Retour » dans la fenêtre du numéro", () => {
                const boutons = [...document.querySelectorAll(".modal:not(.o_inactive_modal) .modal-footer button")].map(
                    (bouton) => net(bouton.textContent)
                );
                return JSON.stringify(boutons) === JSON.stringify(["Ouvrir", "Retour"]) || JSON.stringify(boutons);
            }),
            Dialog.confirm(),
            ...Aite.taperCode("1111"),
            ...Aite.personnes(2),
            ...Aite.ecranCommande(),
            Aite.etatCommande("Table 4 · ouverte par Awa"),
            // Une famille : le mot et le compteur de la famille. Quatre
            // familles : le mot et un seul compteur, le tout dans le bouton.
            ProductScreen.clickDisplayedProduct("Coca-Cola"),
            { content: "« J'envoie » est écrit", trigger: ".actionpad .submit-order .aite-j-envoie:visible" },
            Aite.verifier("une famille : « J'envoie », la famille et son compteur", () => {
                const bouton = document.querySelector(".actionpad .submit-order");
                const texte = net(bouton?.textContent);
                return (
                    (/^J'envoie\s*\S.*1$/.test(texte) &&
                        texte.includes(posmodel.categoryCount[0].name) &&
                        !bouton.querySelector(".aite-total-a-envoyer")) ||
                    texte
                );
            }),
            ProductScreen.clickDisplayedProduct("Poisson braisé"),
            ProductScreen.clickDisplayedProduct("Pizza Reine"),
            ProductScreen.clickDisplayedProduct("Pizza Reine"),
            ProductScreen.clickDisplayedProduct("Glace vanille"),
            Aite.verifier("quatre familles : « J'envoie » et le nombre d'articles, dans le bouton", () => {
                const bouton = document.querySelector(".actionpad .submit-order");
                const texte = net(bouton?.textContent);
                const cadre = bouton.getBoundingClientRect();
                const dedans = [".aite-j-envoie", ".aite-total-a-envoyer"].every((cible) => {
                    const boite = bouton.querySelector(cible)?.getBoundingClientRect();
                    return (
                        boite &&
                        boite.width > 0 &&
                        boite.left >= cadre.left &&
                        boite.right <= cadre.right &&
                        boite.top >= cadre.top &&
                        boite.bottom <= cadre.bottom
                    );
                });
                const deborde =
                    bouton.scrollWidth > bouton.clientWidth + 1 || bouton.scrollHeight > bouton.clientHeight + 1;
                return (
                    (dedans && !deborde && /^J'envoie\s*5$/.test(texte) && posmodel.categoryCount.length === 4) ||
                    `${texte} (dedans : ${dedans}, déborde : ${deborde})`
                );
            }),
            Aite.jEnvoie(),
            ...Aite.planVerrouille(),
            Aite.notificationQuiCommencePar("Envoyé"),
            Aite.tableOccupee("4"),
        ].flat(),
});

registry.category("web_tour.tours").add("AiteDeuxSallesTour", {
    steps: () =>
        [
            ...Aite.planVerrouille(),
            rangeeDesSalles(true),
            {
                content: "les deux boutons de salle",
                trigger: `${RANGEE} .button-floor:nth-of-type(2)`,
            },
        ].flat(),
});
