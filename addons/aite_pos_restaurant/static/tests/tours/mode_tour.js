/* global posmodel */
/** Tour de fumée de l'incrément 1 : la caisse s'ouvre avec le module et
 * reconnaît son mode. Sélecteurs CSS seulement (aucun texte : le tour passe
 * dans toutes les langues). */
import * as Chrome from "@point_of_sale/../tests/tours/utils/chrome_util";
import { registry } from "@web/core/registry";

function verifierMode(attendu) {
    return [
        {
            content: "la caisse est chargée",
            trigger: ".pos",
        },
        {
            // body : en mode, la fenêtre du code d'ouverture couvre la caisse
            // (incrément 2) ; une étape ne peut agir sous une fenêtre.
            content: `le mode « Service à table contrôlé » vaut ${attendu}`,
            trigger: "body",
            run: () => {
                if (posmodel.aiteActif !== attendu) {
                    throw new Error(
                        `aiteActif vaut ${posmodel.aiteActif}, attendu : ${attendu}`
                    );
                }
            },
        },
    ];
}

registry.category("web_tour.tours").add("AiteModeActifTour", {
    steps: () => verifierMode(true),
});

registry.category("web_tour.tours").add("AiteModeInactifTour", {
    steps: () => [
        ...verifierMode(false),
        // 18.0.1.0.19 : le plan à l'échelle n'est que pour la caisse en
        // mode ; hors mode, le plan d'Odoo, tel quel (après l'écran
        // « Ouvrir la caisse » d'Odoo).
        ...Chrome.startPoS(),
        {
            // body : la fenêtre d'ouverture de caisse d'Odoo peut couvrir le
            // plan ; on attend ses tables (10 secondes au plus).
            content: "hors mode, le plan n'est pas mis à l'échelle",
            trigger: "body",
            run: async () => {
                const fin = Date.now() + 10000;
                while (!document.querySelector(".floor-screen .floor-map .table") && Date.now() < fin) {
                    await new Promise((r) => setTimeout(r, 100));
                }
                const plan = document.querySelector(".floor-screen .floor-map");
                const marques = [
                    ".aite-plan-ajuste",
                    ".aite-plan-attente",
                    ".aite-zone-ajustee",
                    ".aite-fond-salle",
                    "[data-aite-echelle]",
                ].filter((selecteur) => document.querySelector(selecteur));
                if (!plan?.querySelector(".table")) {
                    throw new Error("pas de plan d'Odoo");
                }
                const boite = plan.querySelector(".table").parentElement;
                if (marques.length || boite.style.transform) {
                    throw new Error(`plan modifié hors mode : ${marques.join(", ")} ${boite.style.transform}`);
                }
            },
        },
    ],
});
