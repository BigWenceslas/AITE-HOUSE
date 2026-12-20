/* global posmodel */
/** Le rapport avant fermeture en caisse (18.0.1.0.26) :
 * - menu ≡ → « Rapport avant fermeture » → code : le code d'un serveur est
 *   refusé par le serveur (la fenêtre attend un autre code), celui du chef de
 *   salle ouvre le rapport, rendu par le serveur, à l'écran ; « Fermer »
 *   ramène au plan verrouillé ;
 * - depuis la fenêtre de fermeture : sans retaper le code ;
 * - hors connexion : un message, pas de fenêtre du code.
 *
 * Ce fichier est chargé avec les tours de toute la base, gestion comprise :
 * il n'importe que `@web` et les utilitaires des tours. */
import * as Chrome from "@point_of_sale/../tests/tours/utils/chrome_util";
import * as Aite from "@aite_pos_restaurant/../tests/tours/aite_util";
import { registry } from "@web/core/registry";

const RAPPORT = ".modal .aite-rapport-fermeture .aite-rf";

function rapportAffiche() {
    return [
        { content: "le rapport est affiché", trigger: `${RAPPORT} [data-aite="attendu"]` },
        Aite.verifier("le rapport dit « avant fermeture » et l'attendu", () => {
            const rapport = document.querySelector(RAPPORT);
            const etat = rapport.querySelector('[data-aite="etat"]').textContent.trim();
            const attendu = rapport.querySelector('[data-aite="attendu"]').textContent.trim();
            const ouvertes = rapport.querySelectorAll(".aite-rf-ouverte").length;
            return (
                (etat === "AVANT FERMETURE (provisoire)" &&
                    /\d/.test(attendu) &&
                    ouvertes === 1 &&
                    rapport.querySelector('[data-aite-point="ouvertes"]') !== null) ||
                `${etat} | ${attendu} | ${ouvertes} ouverte(s)`
            );
        }),
        { content: "« J'imprime le rapport »", trigger: ".modal .aite-rf-imprimer" },
    ];
}

registry.category("web_tour.tours").add("AiteRapportFermetureMenuTour", {
    steps: () =>
        [
            ...Aite.planVerrouille(),
            Chrome.clickMenuButton(),
            Aite.entreeAite("Rapport avant fermeture"),
            ...Aite.taperCode("1111"),
            Aite.notificationExacte(
                "Seuls le chef de salle et le manager sortent le rapport avant fermeture."
            ),
            Aite.popupCode(),
            ...Aite.taperCode("4444"),
            ...rapportAffiche(),
            { content: "« Fermer »", trigger: ".modal .aite-rf-fermer", run: "click" },
            { content: "le rapport est fermé", trigger: "body:not(:has(.aite-rapport-fermeture))" },
            ...Aite.planVerrouille(),
        ].flat(),
});

registry.category("web_tour.tours").add("AiteRapportFermetureFermetureTour", {
    steps: () =>
        [
            ...Aite.planVerrouille(),
            Chrome.clickMenuButton(),
            Aite.entreeDuMenu("Close Register"),
            ...Aite.taperCode("4444"),
            { content: "la fenêtre de fermeture", trigger: ".modal .close-pos-popup" },
            {
                content: "« Rapport avant fermeture » dans la fenêtre",
                trigger: ".modal .close-pos-popup .aite-rf-bouton",
                run: "click",
            },
            Aite.pasDePopupCode(),
            ...rapportAffiche(),
            { content: "« Fermer »", trigger: ".modal .aite-rf-fermer", run: "click" },
            { content: "la fenêtre de fermeture reste", trigger: ".modal .close-pos-popup" },
            Aite.verifier("abandonner la fenêtre de fermeture", () => {
                posmodel.dialog.closeAll();
                return true;
            }),
            ...Aite.planVerrouille(),
        ].flat(),
});

registry.category("web_tour.tours").add("AiteRapportFermetureHorsLigneTour", {
    steps: () =>
        [
            ...Aite.planVerrouille(),
            Aite.verifier("le poste perd le réseau", () => {
                posmodel.data.network.offline = true;
                return true;
            }),
            Chrome.clickMenuButton(),
            Aite.entreeAite("Rapport avant fermeture"),
            Aite.notificationDanger("rapportHorsLigne"),
            Aite.pasDePopupCode(),
            Aite.verifier("le réseau revient", () => {
                posmodel.data.network.offline = false;
                return true;
            }),
            ...Aite.planVerrouille(),
        ].flat(),
});
