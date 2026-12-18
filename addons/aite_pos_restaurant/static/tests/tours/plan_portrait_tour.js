/* global posmodel */
/** Le dessin portrait (demande du Messager : tablette tenue en portrait,
 * « trop d'espace vide et les tables sont trop petites »), dans une fenêtre
 * de 600 × 960 (la tablette du Messager tenue en portrait, en plein écran).
 * Les deux salles du test (TestToursUneSalle.test_plan_portrait) :
 * - « Main Floor » : tables 5, 4 et 2, chacune avec sa place portrait
 *   (370 × 150, l'une sous l'autre), dans un cadre portrait de 400 × 530 et
 *   avec une image portrait de 400 × 530 ;
 * - « Second Floor » (cadre portrait de 300 × 400) : la table 1 a sa place
 *   portrait, la table 3 n'en a pas (table ajoutée par le client) : la
 *   salle reste en paysage, et la caisse le dit sous le plan.
 * Le tour vérifie :
 * - le dessin portrait, à l'échelle de la place : plus de grande zone vide
 *   (au plus 12 % de la largeur ou de la hauteur), aucune table hors de la
 *   place, aucun chevauchement, chaque table à sa place portrait ;
 * - le repli : une salle dont une table n'a pas de place portrait reste en
 *   paysage, et la phrase sous le plan nomme la table ; une table glissée
 *   de quelques pixels garde le portrait ; une table déplacée (place
 *   paysage changée de 30 pixels) fait revenir sa salle en paysage, la
 *   phrase la nomme, et la remettre rend le portrait ;
 * - la bascule portrait ↔ paysage quand la place change de forme (la
 *   rotation est jouée en réduisant la hauteur de l'écran du plan : la
 *   fenêtre du navigateur des tests ne tourne pas), sans recharger ;
 * - « Modifier le plan » : le dessin paysage d'Odoo, à sa taille ; à la
 *   sortie, le portrait revient ;
 * - une table touchée en portrait s'ouvre (code, personnes), et au retour
 *   le plan est en portrait, la table occupée. */
import * as FloorScreen from "@pos_restaurant/../tests/tours/utils/floor_screen_util";
import * as ProductScreen from "@point_of_sale/../tests/tours/utils/product_screen_util";
import * as Chrome from "@point_of_sale/../tests/tours/utils/chrome_util";
import * as Aite from "@aite_pos_restaurant/../tests/tours/aite_util";
import { registry } from "@web/core/registry";

const CADRE = [400, 530];
const PORTRAIT = { 5: [10, 10, 370, 150], 4: [10, 180, 370, 150], 2: [10, 350, 370, 150] };
// Places paysage (test_plan_portrait).
const PAYSAGE = { 5: [20, 20, 150, 80], 4: [220, 20, 150, 80], 2: [420, 200, 150, 100] };

function plan() {
    return document.querySelector(".floor-screen .floor-map");
}

/** La boîte des tables (mise à l'échelle par transformation) : l'origine
 * des places. */
function boiteDesTables() {
    return plan().querySelector(".table").parentElement.getBoundingClientRect();
}

function tablesALEcran() {
    return [...plan().querySelectorAll(".table")].map((t) => ({
        numero: t.querySelector(".label").textContent.trim(),
        boite: t.getBoundingClientRect(),
    }));
}

/** Aucune table hors de la place du plan, aucun chevauchement. */
function rienDehorsNiDessus() {
    const zone = plan().parentElement.getBoundingClientRect();
    const tables = tablesALEcran();
    const dehors = tables.filter(
        ({ boite: b }) =>
            b.left < zone.left - 0.5 || b.right > zone.right + 0.5 || b.top < zone.top - 0.5 || b.bottom > zone.bottom + 0.5
    );
    const dessus = [];
    for (let i = 0; i < tables.length; i++) {
        for (let j = i + 1; j < tables.length; j++) {
            const a = tables[i].boite;
            const b = tables[j].boite;
            if (a.left < b.right - 0.5 && b.left < a.right - 0.5 && a.top < b.bottom - 0.5 && b.top < a.bottom - 0.5) {
                dessus.push(`${tables[i].numero}/${tables[j].numero}`);
            }
        }
    }
    return { dehors: dehors.map((t) => t.numero), dessus };
}

function dessinPortrait() {
    return Aite.verifier("« Main Floor » en portrait : la place remplie, chaque table à sa place portrait", () => {
        const p = plan();
        const zone = p.parentElement;
        const s = parseFloat(p.dataset.aiteEchelle);
        const attendue = Math.min(zone.clientWidth / CADRE[0], zone.clientHeight / CADRE[1], 1.5);
        const boite = boiteDesTables();
        const videLargeur = 1 - boite.width / zone.clientWidth;
        const videHauteur = 1 - boite.height / zone.clientHeight;
        const mal = tablesALEcran().filter(({ numero, boite: b }) => {
            const [x, y, l, h] = PORTRAIT[numero];
            return (
                Math.abs(b.left - boite.left - x * s) > 1 ||
                Math.abs(b.top - boite.top - y * s) > 1 ||
                Math.abs(b.width - l * s) > 1 ||
                Math.abs(b.height - h * s) > 1
            );
        });
        const { dehors, dessus } = rienDehorsNiDessus();
        const fond = p.querySelector(".aite-fond-salle img");
        return (
            (p.dataset.aiteDessin === "portrait" &&
                Math.abs(s - attendue) < 0.002 &&
                zone.clientHeight > zone.clientWidth &&
                videLargeur <= 0.12 &&
                videHauteur <= 0.12 &&
                !mal.length &&
                !dehors.length &&
                !dessus.length &&
                fond?.naturalWidth === CADRE[0] &&
                fond?.naturalHeight === CADRE[1] &&
                !document.querySelector(".floor-screen .aite-plan-paysage") &&
                !p.classList.contains("aite-plan-attente")) ||
            `dessin ${p.dataset.aiteDessin}, échelle ${s} (attendue ${attendue}), vide ${videLargeur.toFixed(3)} × ${videHauteur.toFixed(3)}, ` +
                `mal placées ${mal.map((t) => t.numero)}, dehors ${dehors}, chevauchements ${dessus}, image ${fond?.naturalWidth}×${fond?.naturalHeight}`
        );
    });
}

function dessinPaysage(raison, numeros = ["2", "4", "5"]) {
    return Aite.verifier(`dessin paysage (${raison})`, () => {
        const p = plan();
        const s = parseFloat(p.dataset.aiteEchelle);
        const boite = boiteDesTables();
        const tables = tablesALEcran();
        const mal = tables.filter(({ numero, boite: b }) => {
            const place = PAYSAGE[numero];
            return place && (Math.abs(b.left - boite.left - place[0] * s) > 1 || Math.abs(b.width - place[2] * s) > 1);
        });
        const { dehors, dessus } = rienDehorsNiDessus();
        const lus = tables.map((t) => t.numero).sort();
        return (
            (p.dataset.aiteDessin === "paysage" &&
                s > 0 &&
                !mal.length &&
                !dehors.length &&
                !dessus.length &&
                JSON.stringify(lus) === JSON.stringify([...numeros].sort()) &&
                !p.classList.contains("aite-plan-attente")) ||
            `dessin ${p.dataset.aiteDessin}, échelle ${s}, tables ${lus}, mal placées ${mal.map((t) => t.numero)}, dehors ${dehors}, chevauchements ${dessus}`
        );
    });
}

/** La phrase écrite sous le plan quand la salle reste en paysage alors que
 * la place est plus haute que large. */
function phraseSousLePlan(attendu) {
    return Aite.verifier(`sous le plan : « ${attendu} »`, () => {
        const phrase = document.querySelector(".floor-screen .aite-plan-paysage");
        const texte = phrase?.textContent || "";
        const boitePlan = plan().getBoundingClientRect();
        const boite = phrase?.getBoundingClientRect();
        return (
            (texte.startsWith("Plan affiché en largeur") &&
                texte.includes(attendu) &&
                boite.top >= boitePlan.bottom - 0.5 &&
                boite.bottom <= phrase.parentElement.getBoundingClientRect().bottom + 0.5) ||
            `phrase « ${texte} »`
        );
    });
}

function table(numero) {
    return posmodel.models["restaurant.table"].find((t) => t.table_number === numero);
}

registry.category("web_tour.tours").add("AitePlanPortraitTour", {
    steps: () =>
        [
            Aite.verifier("fenêtre de 600 × 960 (tablette tenue en portrait)", () => {
                return (window.innerWidth === 600 && window.innerHeight === 960) || `${window.innerWidth} × ${window.innerHeight}`;
            }),
            ...Aite.planVerrouille(),
            {
                content: "marquer la page (la bascule ne recharge pas)",
                trigger: ".floor-screen .floor-map[data-aite-dessin]",
                run: () => {
                    window.aiteMemePage = true;
                },
            },
            dessinPortrait(),
            // Repli : la table 3 de « Second Floor » n'a pas de place portrait.
            ...FloorScreen.clickFloor("Second Floor"),
            dessinPaysage("une table sans place portrait", ["1", "3"]),
            phraseSousLePlan("la table 3 n'a pas de place sur le dessin portrait"),
            ...FloorScreen.clickFloor("Main Floor"),
            dessinPortrait(),
            // Rotation : la place devient plus large que haute, puis redevient haute.
            {
                content: "la tablette tourne en paysage",
                trigger: "body",
                run: () => {
                    document.querySelector(".floor-screen").style.setProperty("height", "430px", "important");
                    window.dispatchEvent(new Event("resize"));
                },
            },
            dessinPaysage("place plus large que haute"),
            {
                content: "la tablette revient en portrait",
                trigger: "body",
                run: () => {
                    document.querySelector(".floor-screen").style.removeProperty("height");
                    window.dispatchEvent(new Event("resize"));
                },
            },
            dessinPortrait(),
            Aite.verifier("même page, sans rechargement", () => window.aiteMemePage === true),
            // Une table glissée de 4 pixels (« Modifier le plan », salle sans grille) :
            // elle garde sa place portrait.
            {
                content: "la table 4 glisse de 4 pixels",
                trigger: "body",
                run: () => {
                    table(4).position_h = 224;
                },
            },
            dessinPortrait(),
            {
                content: "la table 4 revient",
                trigger: "body",
                run: () => {
                    table(4).position_h = 220;
                },
            },
            // Une table déplacée (place paysage changée, autre poste ou « Modifier le plan ») :
            // toute la salle revient en paysage ; remise à sa place, le portrait revient.
            {
                content: "la table 4 est déplacée",
                trigger: "body",
                run: () => {
                    table(4).position_h = 250;
                },
            },
            Aite.verifier("la salle revient en paysage, la table 4 à sa nouvelle place", () => {
                const p = plan();
                const s = parseFloat(p.dataset.aiteEchelle);
                const t4 = tablesALEcran().find((t) => t.numero === "4");
                const { dehors, dessus } = rienDehorsNiDessus();
                return (
                    (p.dataset.aiteDessin === "paysage" &&
                        Math.abs(t4.boite.left - boiteDesTables().left - 250 * s) <= 1 &&
                        !dehors.length &&
                        !dessus.length) ||
                    `dessin ${p.dataset.aiteDessin}, dehors ${dehors}, chevauchements ${dessus}`
                );
            }),
            phraseSousLePlan("la table 4 n'a pas de place sur le dessin portrait"),
            {
                content: "la table 4 est remise à sa place",
                trigger: "body",
                run: () => {
                    table(4).position_h = 220;
                },
            },
            dessinPortrait(),
            // « Modifier le plan » : le dessin paysage d'Odoo, à sa taille.
            {
                content: "entrer dans « Modifier le plan »",
                trigger: "body",
                run: () => {
                    posmodel.isEditMode = true;
                },
            },
            Aite.verifier("en modification, le dessin paysage d'Odoo, sans échelle", () => {
                const p = plan();
                const t5 = [...p.querySelectorAll(".table")].find((t) => t.querySelector(".label").textContent.trim() === "5");
                return (
                    (!p.dataset.aiteDessin && !p.dataset.aiteEchelle && t5.style.left === "20px" && t5.style.width === "150px") ||
                    `dessin ${p.dataset.aiteDessin}, échelle ${p.dataset.aiteEchelle}, table 5 ${t5?.style.left} ${t5?.style.width}`
                );
            }),
            {
                content: "sortir de « Modifier le plan »",
                trigger: "body",
                run: () => {
                    posmodel.isEditMode = false;
                },
            },
            dessinPortrait(),
            // Une table touchée en portrait s'ouvre.
            FloorScreen.clickTable("4"),
            Aite.titreDeLaFenetre(Aite.titre("table", "4")),
            ...Aite.taperCode("1111"),
            ...Aite.personnes(2),
            ...Aite.ecranCommande(),
            ProductScreen.clickDisplayedProduct("Coca-Cola"),
            Chrome.clickPlanButton(),
            ...Aite.planVerrouille(),
            dessinPortrait(),
            Aite.tableOccupee("4"),
        ].flat(),
});
