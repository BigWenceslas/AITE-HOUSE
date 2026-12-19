/* global posmodel, luxon */
/** « J'envoie » sur une addition déjà envoyée (constat du Messager, vidéo du
 * 19/12/2026 : « lorsque l'on ajoute un nouvel article dans une commande déjà
 * envoyée, ça ne part pas » ; R29 à chaque toucher).
 *
 * Écrits avant la correction : ils reproduisent le défaut.
 *
 * - AiteEnvoiHorlogeEnRetardTour : la tablette retarde de 10 minutes sur le
 *   serveur. Odoo 18 publié après mars 2025 (pas celui du 19/03/2025) date
 *   chaque envoi avec l'horloge du poste (`metadata.serverDate`), et le
 *   serveur refuse un envoi daté d'avant le dernier qu'il a enregistré
 *   (« Preparation changes were outdated ») ; il le date, lui, à son heure.
 *   Le premier envoi de la table passe ; tout ajout ensuite restait « à
 *   envoyer » et R29 s'affichait, à chaque toucher. Trois envois successifs
 *   doivent partir, sans R29.
 * - AiteEnvoiConflitTour : la protection voulue de R29 tient toujours. Un
 *   autre poste envoie sur la table pendant qu'on y ajoute un article : le
 *   premier « J'envoie » ne fait rien partir et affiche R29 ; le second
 *   envoie l'article, une seule fois.
 * - AiteAnnulationHorlogeEnRetardTour : AiteAnnulationTour, la tablette
 *   retardant de 10 minutes : l'annulation (datée par AITE) n'est pas
 *   refusée non plus. */
import * as Dialog from "@point_of_sale/../tests/tours/utils/dialog_util";
import * as ProductScreen from "@point_of_sale/../tests/tours/utils/product_screen_util";
import * as FloorScreen from "@pos_restaurant/../tests/tours/utils/floor_screen_util";
import * as Aite from "@aite_pos_restaurant/../tests/tours/aite_util";
import { registry } from "@web/core/registry";

/** L'horloge de la tablette (celle de luxon, comme `freezeDateTime`
 * d'Odoo) retarde de `minutes` sur celle du serveur. */
function horlogeEnRetard(minutes) {
    return {
        content: `l'horloge de la tablette retarde de ${minutes} minutes`,
        trigger: "body",
        run() {
            const { DateTime } = luxon;
            DateTime.now = () => DateTime.fromMillis(Date.now() - minutes * 60 * 1000);
        },
    };
}

function ouvrirLaTable5(personnes = null) {
    return [
        FloorScreen.clickTable("5"),
        ...Aite.taperCode("1111"),
        ...(personnes ? Aite.personnes(personnes) : []),
        ...Aite.ecranCommande(),
    ];
}

/** « J'envoie » a fait partir l'addition : retour au plan, pas de R29, et
 * plus rien à envoyer sur la table 5. */
function parti() {
    return [
        ...Aite.planVerrouille(),
        Aite.pasDeNotification("R29"),
        Aite.verifier("plus rien à envoyer sur la table 5", () => {
            const table = posmodel.models["restaurant.table"].find((t) => t.table_number === 5);
            const addition = table && posmodel.getActiveOrdersOnTable(table)[0];
            if (!addition) {
                return "pas d'addition sur la table 5";
            }
            const reste = posmodel.getOrderChanges(false, addition).count;
            return reste === 0 || `${reste} article(s) encore à envoyer`;
        }),
    ];
}

function attendre(ms) {
    return {
        content: `attendre ${ms} ms`,
        trigger: "body",
        async run() {
            await new Promise((r) => setTimeout(r, ms));
        },
    };
}

registry.category("web_tour.tours").add("AiteEnvoiHorlogeEnRetardTour", {
    steps: () =>
        [
            horlogeEnRetard(10),
            ...Aite.planVerrouille(),
            // Premier envoi de la table : il passe.
            ...ouvrirLaTable5("2"),
            ProductScreen.clickDisplayedProduct("Coca-Cola"),
            ProductScreen.clickDisplayedProduct("Water"),
            Aite.jEnvoie(),
            ...parti(),
            // On rouvre la table et on ajoute deux articles : la vidéo.
            ...ouvrirLaTable5(),
            ProductScreen.clickDisplayedProduct("Minute Maid"),
            ProductScreen.clickDisplayedProduct("Minute Maid"),
            Aite.jEnvoie(),
            ...parti(),
            // Et encore une fois, sur une ligne déjà envoyée.
            ...ouvrirLaTable5(),
            ProductScreen.clickDisplayedProduct("Coca-Cola"),
            Aite.jEnvoie(),
            ...parti(),
        ].flat(),
});

registry.category("web_tour.tours").add("AiteEnvoiConflitTour", {
    steps: () =>
        [
            ...Aite.planVerrouille(),
            ...ouvrirLaTable5("2"),
            ProductScreen.clickDisplayedProduct("Coca-Cola"),
            Aite.jEnvoie(),
            ...parti(),
            ...ouvrirLaTable5(),
            ProductScreen.clickDisplayedProduct("Water"),
            {
                // Un autre poste vient d'envoyer sur la table 5 : le serveur
                // tient un envoi plus récent que celui que ce poste connaît
                // (deux postes ne peuvent pas être joués par un tour).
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
            // Odoo prévient (« commande dépassée »), puis R29 : rien n'est parti.
            Dialog.confirm(),
            Aite.notificationDanger("R29"),
            ...Aite.ecranCommande(),
            Aite.verifier("Water reste à envoyer", () => {
                const reste = posmodel.getOrderChanges(false, posmodel.get_order()).count;
                return reste === 1 || `${reste} à envoyer`;
            }),
            // Le second toucher (l'autre poste est passé depuis plus d'une
            // seconde) envoie Water.
            attendre(2500),
            Aite.jEnvoie(),
            ...parti(),
        ].flat(),
});

registry.category("web_tour.tours").add("AiteAnnulationHorlogeEnRetardTour", {
    steps: () => [
        horlogeEnRetard(10),
        ...registry.category("web_tour.tours").get("AiteAnnulationTour").steps(),
        // Le serveur a gardé l'annulation : rien à envoyer, pas de second
        // bon « annulé » en attente.
        Aite.verifier("plus rien à envoyer sur la table 5", () => {
            const table = posmodel.models["restaurant.table"].find((t) => t.table_number === 5);
            const addition = table && posmodel.getActiveOrdersOnTable(table)[0];
            const reste = addition ? posmodel.getOrderChanges(false, addition).count : -1;
            return reste === 0 || `${reste} changement(s) à envoyer`;
        }, 8000),
    ],
});
