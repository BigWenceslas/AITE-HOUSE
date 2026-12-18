/* global posmodel */
/** 18.0.1.0.17 — « le plus simple possible pour les serveurs » (demande du
 * Messager, grande salle de 63 tables, seule salle de la caisse jusqu'en
 * 18.0.1.0.4 d'aite_resto_messager). AiteUneSalleTour, sur une caisse qui
 * n'a qu'une salle :
 * - la rangée du bouton « Salle » est masquée, sa place revient au plan ;
 * - le numéro de chaque table est gros, la légende tient sur une ligne ;
 * - le plan est mis à l'échelle de sa place, sans défilement (18.0.1.0.19) ;
 * - la liste du téléphone est faite de cartes compactes ;
 * - le bouton « Table » de la barre s'appelle « Table », la fenêtre du numéro
 *   propose « Ouvrir » et « Retour » ;
 * - « J'envoie » reste écrit sur le bouton quand la commande touche plus de
 *   deux familles, avec un seul compteur (le nombre d'articles).
 * AiteDeuxSallesTour : avec deux salles, la rangée des salles est là, la
 * phrase d'état y est écrite, chaque salle est à l'échelle de son dessin
 * (18.0.1.0.20).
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
            Aite.verifier("le plan est à l'échelle de sa place, sans défilement (18.0.1.0.19)", () => {
                const plan = document.querySelector(".floor-screen .floor-map");
                const zone = plan.parentElement;
                const cadre = zone.getBoundingClientRect();
                const s = parseFloat(plan.dataset.aiteEchelle);
                const dehors = [...plan.querySelectorAll(".table")].filter((table) => {
                    const b = table.getBoundingClientRect();
                    return b.left < cadre.left - 0.5 || b.right > cadre.right + 0.5 || b.top < cadre.top - 0.5 || b.bottom > cadre.bottom + 0.5;
                });
                return (
                    (s > 0 &&
                        s <= 1.5 &&
                        getComputedStyle(zone).overflowY === "hidden" &&
                        !dehors.length &&
                        posmodel.floorPlanStyle === "default") ||
                    `échelle ${s}, ${dehors.length} table(s) dehors, défilement ${getComputedStyle(zone).overflowY}`
                );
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
            // Téléphone : la caisse remplace le plan par une liste de cartes.
            {
                content: "la liste du téléphone",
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

/** 18.0.1.0.20 — deux salles (au Messager, « Salle » et « À emporter »),
 * sur la tablette du Messager (960 × 600). Les deux salles du test (voir
 * TestToursUneSalle.test_deux_salles) : « Main Floor », tables 5, 4 et 2
 * dans 570 × 300 pixels et une image de fond de 700 × 350 (dessin de
 * 700 × 350) ; « Second Floor », tables 1 et 3 dans 140 × 500, sans image.
 * - la rangée des onglets des salles est là, la phrase d'état y est écrite
 *   (pas de rangée à elle), le plan commence juste dessous ; la rangée est
 *   basse (au plus 50 points ; 44 mesurés) et les onglets restent
 *   touchables (au moins 36 points de haut, 60 de large) ;
 * - chaque salle est à l'échelle de SON dessin (tables et image de la salle
 *   affichée), refaite au changement de salle, dans les deux sens ; le plan
 *   n'est jamais masqué au changement de salle, pas même le temps d'une
 *   image (un observateur note toute apparition de aite-plan-attente) ;
 * - une table de la deuxième salle s'ouvre ; au retour, la deuxième salle
 *   est toujours affichée, à son échelle ;
 * - sur un téléphone : la liste, les onglets des salles toujours là, la
 *   liste suit la salle choisie. */
const DESSINS = { "Main Floor": [700, 350], "Second Floor": [140, 500] };

function salleALEchelle(nom, numeros) {
    return Aite.verifier(`« ${nom} » à l'échelle de son dessin, tables ${numeros.join(", ")}`, () => {
        const plan = document.querySelector(".floor-screen .floor-map");
        const zone = zoneDuPlan();
        const active = document.querySelector(`${RANGEE} .button-floor.active`)?.textContent.trim();
        const [largeur, hauteur] = DESSINS[nom];
        const attendue = Math.min(zone.clientWidth / largeur, zone.clientHeight / hauteur, 1.5);
        const s = parseFloat(plan?.dataset.aiteEchelle);
        const lus = [...plan.querySelectorAll(".table .label")].map((l) => l.textContent.trim()).sort();
        const fond = plan.querySelector(".aite-fond-salle img");
        const avecImage = nom === "Main Floor";
        return (
            (active === nom &&
                Math.abs(s - attendue) < 0.002 &&
                JSON.stringify(lus) === JSON.stringify([...numeros].sort()) &&
                Boolean(fond) === avecImage &&
                (!fond || Math.abs(fond.parentElement.getBoundingClientRect().width - largeur * s) < 1.5) &&
                !plan.classList.contains("aite-plan-attente")) ||
            `onglet ${active}, échelle ${s} au lieu de ${attendue}, tables ${lus}, image ${Boolean(fond)}`
        );
    });
}

registry.category("web_tour.tours").add("AiteDeuxSallesTour", {
    steps: () =>
        [
            ...Aite.planVerrouille(),
            rangeeDesSalles(true),
            {
                content: "les deux boutons de salle",
                trigger: `${RANGEE} .button-floor:nth-of-type(2)`,
            },
            Aite.verifier("la phrase d'état est dans la rangée des salles, le plan juste dessous", () => {
                const rangee = document.querySelector(RANGEE).parentElement;
                const phrases = document.querySelectorAll(".floor-screen .aite-plan-etat");
                const phrase = rangee.querySelector(".aite-plan-etat");
                const plan = document.querySelector(".floor-screen .floor-map");
                const ecart = plan.getBoundingClientRect().top - rangee.getBoundingClientRect().bottom;
                const haut = phrase && phrase.getBoundingClientRect();
                const onglet = document.querySelector(`${RANGEE} .button-floor`).getBoundingClientRect();
                return (
                    (phrases.length === 1 &&
                        phrase &&
                        rangee.classList.contains("aite-salles") &&
                        haut.left >= onglet.right &&
                        haut.top < onglet.bottom &&
                        Math.abs(ecart) < 2) ||
                    `${phrases.length} phrase(s), dans la rangée : ${Boolean(phrase)}, écart ${ecart}`
                );
            }),
            Aite.verifier("la rangée des salles est basse, les onglets touchables", () => {
                const rangee = document.querySelector(RANGEE).parentElement.getBoundingClientRect();
                const onglets = [...document.querySelectorAll(`${RANGEE} .button-floor`)].map((b) =>
                    b.getBoundingClientRect()
                );
                return (
                    (rangee.height <= 50 && onglets.every((o) => o.height >= 36 && o.width >= 60)) ||
                    `rangée de ${rangee.height} points, onglets ${onglets.map((o) => `${o.width}×${o.height}`)}`
                );
            }),
            planAlEchelle(),
            salleALEchelle("Main Floor", ["2", "4", "5"]),
            {
                content: "observer le plan pendant les changements de salle",
                trigger: ".floor-screen .floor-map[data-aite-echelle]",
                run: () => {
                    window.aiteMasque = 0;
                    window.aiteObservateur = new MutationObserver(() => {
                        if (document.querySelector(".floor-screen .aite-plan-attente")) {
                            window.aiteMasque++;
                        }
                    });
                    window.aiteObservateur.observe(document.querySelector(".floor-screen"), {
                        subtree: true,
                        childList: true,
                        attributes: true,
                        attributeFilter: ["class"],
                    });
                },
            },
            ...FloorScreen.clickFloor("Second Floor"),
            salleALEchelle("Second Floor", ["1", "3"]),
            planAlEchelle(),
            ...FloorScreen.clickFloor("Main Floor"),
            salleALEchelle("Main Floor", ["2", "4", "5"]),
            ...FloorScreen.clickFloor("Second Floor"),
            salleALEchelle("Second Floor", ["1", "3"]),
            Aite.verifier("le plan n'a jamais été masqué en changeant de salle", () => {
                window.aiteObservateur?.disconnect();
                return window.aiteMasque === 0 || `masqué ${window.aiteMasque} fois`;
            }),
            // Une table de la deuxième salle s'ouvre ; au retour, la même salle.
            FloorScreen.clickTable("3"),
            Aite.titreDeLaFenetre(Aite.titre("table", "3")),
            ...Aite.taperCode("1111"),
            ...Aite.personnes(2),
            ...Aite.ecranCommande(),
            ProductScreen.clickDisplayedProduct("Coca-Cola"),
            Chrome.clickPlanButton(),
            ...Aite.planVerrouille(),
            salleALEchelle("Second Floor", ["1", "3"]),
            { content: "la pastille de la table 3", trigger: ".floor-map .table .order-count:visible" },
            // Téléphone : la liste ; les onglets des salles restent, la liste
            // suit la salle choisie.
            { content: "écran de téléphone", trigger: "body", run: () => ecranDeTelephone(true) },
            { content: "la liste est affichée", trigger: ".floor-screen .floor-kanban .table" },
            rangeeDesSalles(true),
            Aite.verifier("la liste : les tables de la salle choisie, les deux onglets visibles", () => {
                const lus = [...document.querySelectorAll(".floor-kanban .table .label")].map((l) =>
                    l.textContent.trim()
                );
                const onglets = [...document.querySelectorAll(`${RANGEE} .button-floor`)].filter(
                    (b) => b.getBoundingClientRect().width > 0
                );
                return (
                    (JSON.stringify(lus.sort()) === JSON.stringify(["1", "3"]) && onglets.length === 2) ||
                    `${lus} / ${onglets.length} onglet(s)`
                );
            }),
            ...FloorScreen.clickFloor("Main Floor"),
            Aite.verifier("la liste passe à l'autre salle", () => {
                const lus = [...document.querySelectorAll(".floor-kanban .table .label")].map((l) =>
                    l.textContent.trim()
                );
                return JSON.stringify(lus.sort()) === JSON.stringify(["2", "4", "5"]) || String(lus);
            }),
            { content: "écran de tablette", trigger: "body", run: () => ecranDeTelephone(false) },
            { content: "le plan est revenu", trigger: ".floor-screen:not(:has(.floor-kanban)) .floor-map[data-aite-echelle] .table" },
            salleALEchelle("Main Floor", ["2", "4", "5"]),
            planAlEchelle(),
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

/** L'échelle du plan (18.0.1.0.19 : le plan est mis à l'échelle de sa
 * place) ; les tailles du dessin se comparent en pixels du plan. */
function echelle() {
    return parseFloat(document.querySelector(".floor-screen .floor-map")?.dataset.aiteEchelle) || 1;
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
            const enColonne = boites["durée"].top >= boites["numéro"].bottom - 8 * echelle();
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
                        Math.round(basse.getBoundingClientRect().height / echelle()) === 41 &&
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

/** 18.0.1.0.19 — la tablette du Messager (Lenovo de 8 pouces : 960 × 600
 * points en plein écran). Odoo y mettait la liste des tables (fenêtre de
 * moins de 992 pixels) ; en mode, la caisse décide par l'écran de l'appareil.
 * AitePlanTabletteTour, dans une fenêtre de 960 × 600 :
 * - le plan dessiné, à l'échelle de sa place, sans défilement ;
 * - la table touchée s'ouvre (fenêtre du code de CETTE table) ;
 * - durée, pastille rouge et numéro gardent une taille lisible à l'écran ;
 * - un écran de téléphone (imité) donne la liste, à la largeur de la
 *   fenêtre ; retour à l'écran de la tablette : le plan, même si le style
 *   « kanban » était resté choisi (ancien choix gardé par le navigateur) ;
 * - plein écran demandé après un toucher (au clic qui le suit), jamais à
 *   la souris. */
function zoneDuPlan() {
    return document.querySelector(".floor-screen .floor-map")?.parentElement;
}

function planAlEchelle() {
    return Aite.verifier("le plan dessiné, à l'échelle de sa place, sans défilement", () => {
        const plan = document.querySelector(".floor-screen .floor-map");
        const zone = zoneDuPlan();
        if (!plan || !zone || document.querySelector(".floor-screen .floor-kanban")) {
            return "pas de plan dessiné";
        }
        const cadre = zone.getBoundingClientRect();
        const s = parseFloat(plan.dataset.aiteEchelle);
        const tables = [...plan.querySelectorAll(".table")].map((table) => table.getBoundingClientRect());
        const dehors = tables.filter(
            (b) => b.left < cadre.left - 0.5 || b.right > cadre.right + 0.5 || b.top < cadre.top - 0.5 || b.bottom > cadre.bottom + 0.5
        ).length;
        const croisees = tables.filter((a, i) => tables.slice(i + 1).some((b) => seCroisent(a, b))).length;
        return (
            (window.innerWidth < 992 &&
                posmodel.floorPlanStyle === "default" &&
                s > 0 &&
                s <= 1.5 &&
                getComputedStyle(zone).overflowY === "hidden" &&
                zone.scrollWidth <= zone.clientWidth + 1 &&
                tables.length > 0 &&
                !dehors &&
                !croisees &&
                !plan.classList.contains("aite-plan-attente")) ||
            `fenêtre ${window.innerWidth}, style ${posmodel.floorPlanStyle}, échelle ${s}, ${dehors} dehors, ${croisees} croisées`
        );
    });
}

/** Imite l'écran d'un téléphone (390 × 844, tactile) ou rend l'écran réel. */
function ecranDeTelephone(oui) {
    if (oui) {
        const paysage = () => window.innerWidth >= window.innerHeight;
        window.__aiteEcran = {
            matchMedia: window.matchMedia,
            width: Object.getOwnPropertyDescriptor(Screen.prototype, "width"),
            height: Object.getOwnPropertyDescriptor(Screen.prototype, "height"),
        };
        Object.defineProperty(Screen.prototype, "width", { get: () => (paysage() ? 844 : 390), configurable: true });
        Object.defineProperty(Screen.prototype, "height", { get: () => (paysage() ? 390 : 844), configurable: true });
        const origine = window.matchMedia.bind(window);
        window.matchMedia = (requete) =>
            requete === "(pointer: coarse)" ? { matches: true, media: requete } : origine(requete);
    } else if (window.__aiteEcran) {
        Object.defineProperty(Screen.prototype, "width", window.__aiteEcran.width);
        Object.defineProperty(Screen.prototype, "height", window.__aiteEcran.height);
        window.matchMedia = window.__aiteEcran.matchMedia;
        delete window.__aiteEcran;
    }
    window.dispatchEvent(new Event("resize"));
}

function espionPleinEcran(oui) {
    const racine = document.documentElement;
    if (oui) {
        window.__aitePlein = { demandes: 0, origine: racine.requestFullscreen };
        // Chrome sans interface peut dire le plein écran indisponible.
        Object.defineProperty(document, "fullscreenEnabled", { get: () => true, configurable: true });
        racine.requestFullscreen = () => {
            window.__aitePlein.demandes++;
            return Promise.resolve();
        };
    } else {
        racine.requestFullscreen = window.__aitePlein.origine;
        delete document.fullscreenEnabled;
    }
}

function demandesDePleinEcran(attendu, content) {
    return Aite.verifier(content, () => window.__aitePlein.demandes === attendu || `${window.__aitePlein.demandes} demande(s)`);
}

registry.category("web_tour.tours").add("AitePlanTabletteTour", {
    steps: () =>
        [
            ...Aite.planVerrouille(),
            planAlEchelle(),
            // Toucher une table du plan à l'échelle ouvre CETTE table.
            FloorScreen.clickTable("4"),
            Aite.titreDeLaFenetre(Aite.titre("table", "4")),
            ...Aite.taperCode("1111"),
            ...Aite.personnes(2),
            ...Aite.ecranCommande(),
            ProductScreen.clickDisplayedProduct("Coca-Cola"),
            Chrome.clickPlanButton(),
            ...Aite.planVerrouille(),
            planAlEchelle(),
            { content: "la pastille de la table 4", trigger: ".floor-map .table .order-count:visible" },
            Aite.verifier("numéro, durée et pastille rouge lisibles à l'écran", () => {
                const s = echelle();
                const table = tableDuPlan(4);
                const aLEcran = (sel) => parseFloat(getComputedStyle(table.querySelector(sel)).fontSize) * s;
                const duree = table.querySelector(".aite-duree");
                const dureeLisible = s < 0.5 ? getComputedStyle(duree).display === "none" : aLEcran(".aite-duree") >= 10.9;
                const cadre = table.getBoundingClientRect();
                const pastille = table.querySelector(".order-count").getBoundingClientRect();
                return (
                    (aLEcran(".label") >= 12.9 && dureeLisible && aLEcran(".order-count") >= 10.9 && dans(pastille, cadre)) ||
                    `échelle ${s} : numéro ${aLEcran(".label")}, durée ${aLEcran(".aite-duree")}, pastille ${aLEcran(".order-count")}`
                );
            }),
            // Un téléphone : la liste, à la largeur de la fenêtre (elle la
            // suit quand la fenêtre change, rotation comprise).
            { content: "écran de téléphone", trigger: "body", run: () => ecranDeTelephone(true) },
            { content: "la liste est affichée", trigger: ".floor-screen .floor-kanban .table" },
            Aite.verifier("la liste a la largeur de la fenêtre, sans défilement en largeur", () => {
                const plan = document.querySelector(".floor-screen .floor-map");
                const zone = zoneDuPlan();
                return (
                    (posmodel.floorPlanStyle === "kanban" &&
                        Math.abs(plan.getBoundingClientRect().width - window.innerWidth) < 1 &&
                        zone.scrollWidth <= zone.clientWidth + 1 &&
                        !plan.dataset.aiteEchelle) ||
                    `liste ${plan.getBoundingClientRect().width} dans ${window.innerWidth}, contenu ${zone.scrollWidth}/${zone.clientWidth}`
                );
            }),
            // Retour à l'écran de la tablette : le plan revient.
            { content: "écran de tablette", trigger: "body", run: () => ecranDeTelephone(false) },
            { content: "le plan est revenu", trigger: ".floor-screen:not(:has(.floor-kanban)) .floor-map[data-aite-echelle] .table" },
            planAlEchelle(),
            // Le style « kanban » resté choisi (localStorage d'Odoo) ne bloque
            // plus la tablette en liste : il est refait au changement de taille.
            {
                content: "style « kanban » imposé",
                trigger: "body",
                run: () => {
                    posmodel.floorPlanStyle = "kanban";
                    window.dispatchEvent(new Event("resize"));
                },
            },
            { content: "le plan est revenu (2)", trigger: ".floor-screen:not(:has(.floor-kanban)) .floor-map[data-aite-echelle] .table" },
            planAlEchelle(),
            // Plein écran : demandé après un toucher, jamais à la souris.
            { content: "espion du plein écran", trigger: "body", run: () => espionPleinEcran(true) },
            {
                content: "un clic à la souris",
                trigger: ".floor-screen .aite-plan-etat",
                run: () => document.querySelector(".floor-screen .aite-plan-etat").click(),
            },
            demandesDePleinEcran(0, "aucune demande de plein écran à la souris"),
            {
                content: "un toucher (touchend, puis le clic)",
                trigger: ".floor-screen .aite-plan-etat",
                run: () => {
                    const phrase = document.querySelector(".floor-screen .aite-plan-etat");
                    phrase.dispatchEvent(new Event("touchend", { bubbles: true }));
                    phrase.click();
                },
            },
            demandesDePleinEcran(1, "une demande de plein écran après le toucher"),
            { content: "fin de l'espion", trigger: "body", run: () => espionPleinEcran(false) },
        ].flat(),
});
