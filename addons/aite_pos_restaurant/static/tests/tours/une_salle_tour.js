/* global posmodel */
/** 18.0.1.0.17 — « le plus simple possible pour les serveurs » (demande du
 * Messager, grande salle de 63 tables). AiteUneSalleTour, sur une caisse qui
 * n'a qu'une salle :
 * - la rangée du bouton « Salle » est masquée, sa place revient au plan ;
 * - le numéro de chaque table est gros, la légende tient sur une ligne ;
 * - la liste des petits écrans (téléphone, tablette en portrait) est faite de
 *   cartes compactes ;
 * - le bouton « Table » de la barre s'appelle « Table », la fenêtre du numéro
 *   propose « Ouvrir » et « Retour » ;
 * - « J'envoie » reste écrit sur le bouton quand la commande touche plus de
 *   deux familles, avec un seul compteur (le nombre d'articles).
 * AiteDeuxSallesTour : avec deux salles, la rangée des salles est là.
 * AiteTableBasseTour : une table basse et large (150 × 41 pixels, comme
 * celles du plan du Messager) porte son numéro, sa durée et la pastille rouge
 * sur une ligne, dans la table ; une table haute garde le numéro au-dessus de
 * la durée. */
import * as Chrome from "@point_of_sale/../tests/tours/utils/chrome_util";
import * as Dialog from "@point_of_sale/../tests/tours/utils/dialog_util";
import * as FloorScreen from "@pos_restaurant/../tests/tours/utils/floor_screen_util";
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

// ----------------------------------------------------------------------
// Table basse : numéro, durée et pastille sur une ligne, dans la table
// ----------------------------------------------------------------------

function tableDuPlan(numero) {
    return [...document.querySelectorAll(".floor-screen .floor-map .table")].find(
        (el) => el.querySelector(".label")?.textContent.trim() === String(numero)
    );
}

/** La boîte du TEXTE d'un élément (pas celle de son conteneur). */
function boiteDuTexte(element) {
    const plage = document.createRange();
    plage.selectNodeContents(element);
    return plage.getBoundingClientRect();
}

const dans = (a, b) =>
    a.left >= b.left - 0.5 && a.right <= b.right + 0.5 && a.top >= b.top - 0.5 && a.bottom <= b.bottom + 0.5;
const seCroisent = (a, b) =>
    a.left < b.right - 0.5 && b.left < a.right - 0.5 && a.top < b.bottom - 0.5 && b.top < a.bottom - 0.5;

/** La table `numero` : son numéro, sa durée (`duree` attendue) et, si
 * `pastille`, sa pastille rouge sont entièrement dans la table, sans se
 * recouvrir ni être coupés. `disposition` : « ligne » (table basse : la durée
 * à droite du numéro) ou « colonne » (la durée sous le numéro). */
function lisible(numero, { duree, pastille = false, disposition }) {
    return Aite.verifier(
        `table ${numero} : numéro, « ${duree} »${pastille ? ", pastille" : ""} lisibles en ${disposition}`,
        () => {
            const el = tableDuPlan(numero);
            const label = el?.querySelector(".label");
            const elDuree = el?.querySelector(".aite-duree");
            const elPastille = el?.querySelector(".order-count");
            if (!label || !elDuree || Boolean(elPastille) !== pastille) {
                return `numéro ${Boolean(label)}, durée ${Boolean(elDuree)}, pastille ${Boolean(elPastille)}`;
            }
            if (net(elDuree.textContent) !== duree) {
                return `durée « ${net(elDuree.textContent)} »`;
            }
            const cadre = el.getBoundingClientRect();
            const boites = {
                numéro: boiteDuTexte(label),
                durée: boiteDuTexte(elDuree),
                ...(pastille ? { pastille: elPastille.getBoundingClientRect() } : {}),
            };
            const noms = Object.keys(boites);
            for (const nom of noms) {
                if (!boites[nom].width || !dans(boites[nom], cadre)) {
                    return `${nom} hors de la table`;
                }
            }
            for (let i = 0; i < noms.length; i++) {
                for (let j = i + 1; j < noms.length; j++) {
                    if (seCroisent(boites[noms[i]], boites[noms[j]])) {
                        return `${noms[i]} et ${noms[j]} se recouvrent`;
                    }
                }
            }
            if (elDuree.scrollWidth > elDuree.clientWidth + 1) {
                return "durée coupée";
            }
            const enLigne = boites["durée"].left >= boites["numéro"].right - 0.5;
            const enColonne = boites["durée"].top >= boites["numéro"].bottom - 8;
            return (disposition === "ligne" ? enLigne && !enColonne : enColonne && !enLigne) || "mauvaise disposition";
        }
    );
}

registry.category("web_tour.tours").add("AiteTableBasseTour", {
    steps: () =>
        [
            ...Aite.planVerrouille(),
            Aite.verifier("la table 4 est basse, la table 5 ne l'est pas", () => {
                const basse = tableDuPlan(4);
                const haute = tableDuPlan(5);
                return (
                    (basse.dataset.aiteBasse === "oui" &&
                        Math.round(basse.getBoundingClientRect().height) === 41 &&
                        haute.dataset.aiteBasse === undefined) ||
                    `${basse.dataset.aiteBasse} / ${haute.dataset.aiteBasse}`
                );
            }),
            Aite.verifier("libre, la table basse garde son gros numéro au milieu", () => {
                const basse = tableDuPlan(4);
                const numero = boiteDuTexte(basse.querySelector(".label"));
                const cadre = basse.getBoundingClientRect();
                const milieu = Math.abs((numero.left + numero.right) / 2 - (cadre.left + cadre.right) / 2);
                return (
                    (parseFloat(getComputedStyle(basse.querySelector(".label")).fontSize) >= 26 &&
                        dans(numero, cadre) &&
                        milieu < 2) ||
                    `écart au milieu ${milieu}`
                );
            }),
            // La table basse et une table haute, ouvertes et envoyées.
            FloorScreen.clickTable("4"),
            ...Aite.taperCode("1111"),
            ...Aite.personnes(2),
            ...Aite.ecranCommande(),
            ProductScreen.clickDisplayedProduct("Coca-Cola"),
            Aite.jEnvoie(),
            ...Aite.planVerrouille(),
            FloorScreen.clickTable("5"),
            ...Aite.taperCode("1111"),
            ...Aite.personnes(2),
            ...Aite.ecranCommande(),
            ProductScreen.clickDisplayedProduct("Coca-Cola"),
            Aite.jEnvoie(),
            ...Aite.planVerrouille(),
            Aite.couleurDeLaTable("4", "vert"),
            lisible("4", { duree: "0 min", disposition: "ligne" }),
            lisible("5", { duree: "0 min", disposition: "colonne" }),
            // Plus d'une heure après : orange, « 1 h 15 ».
            Aite.avancerLHorloge("5", 75),
            Aite.couleurDeLaTable("4", "orange"),
            lisible("4", { duree: "1 h 15", disposition: "ligne" }),
            lisible("5", { duree: "1 h 15", disposition: "colonne" }),
            // Un produit de plus, pas encore envoyé : la pastille rouge.
            FloorScreen.clickTable("4"),
            ...Aite.taperCode("1111"),
            ...Aite.ecranCommande(),
            ProductScreen.clickDisplayedProduct("Coca-Cola"),
            Chrome.clickPlanButton(),
            ...Aite.planVerrouille(),
            { content: "la pastille de la table 4", trigger: ".floor-map .table[data-aite-basse] .order-count:visible" },
            lisible("4", { duree: "1 h 15", pastille: true, disposition: "ligne" }),
            Aite.verifier("la pastille de la table basse ne mord sur aucune autre table", () => {
                const pastille = tableDuPlan(4).querySelector(".order-count").getBoundingClientRect();
                const autres = [...document.querySelectorAll(".floor-map .table")].filter(
                    (el) => el !== tableDuPlan(4)
                );
                return !autres.some((el) => seCroisent(pastille, el.getBoundingClientRect())) || "elle mord";
            }),
        ].flat(),
});
