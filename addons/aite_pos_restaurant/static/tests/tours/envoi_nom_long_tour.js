/* global posmodel */
/** 18.0.1.0.18 — la rangée du bas « J'envoie / J'encaisse » avec une famille
 * au nom long à envoyer (« Sodas & jus en bouteille », carte du Messager).
 * Avant la correction, sur une tablette de 1 024 pixels, le nom sortait du
 * bouton « J'envoie », les compteurs passaient sur « J'encaisse » et la
 * rangée dépassait du volet de gauche. Depuis, les familles sont écrites
 * sous le mot « J'envoie », sur toute la largeur du bouton.
 *
 * Les tours mesurent dans le navigateur, à la largeur posée par le test
 * (`browser_size`, vérifiée à la première étape) :
 * - AiteEnvoiNomLong1024Tour : tablette en paysage, 1 024 × 768 ;
 * - AiteEnvoiNomLong1280Tour : 1 280 × 800.
 * Une famille au nom long seule, puis avec une famille au nom court, un
 * compteur à deux chiffres, trois familles (le mot et un seul compteur),
 * deux familles qui commencent pareil (« Vins blancs », « Vins rouges » :
 * écrites en entier, sinon le serveur ne les distingue plus), enfin le nom
 * le plus long de la carte (coupé par des points de suspension). La hauteur
 * de la rangée ne change pas d'un cas à l'autre : le pavé de chiffres ne
 * bouge pas sous le doigt.
 * - AiteEnvoiRetourPaiement1024Tour : la même rangée après un « Retour »
 *   depuis l'écran de paiement, sur la tablette de 1 024 pixels. Odoo y
 *   laisse alors sa flèche de retour, qui prend 56 pixels à la rangée :
 *   un nom court (« Pizzas ») doit y rester écrit en entier. */
import * as FloorScreen from "@pos_restaurant/../tests/tours/utils/floor_screen_util";
import * as ProductScreen from "@point_of_sale/../tests/tours/utils/product_screen_util";
import * as PaymentScreen from "@point_of_sale/../tests/tours/utils/payment_screen_util";
import * as Aite from "@aite_pos_restaurant/../tests/tours/aite_util";
import { registry } from "@web/core/registry";

const NOM_LONG = "Sodas & jus en bouteille";
const NOM_TRES_LONG = "Jus frais, milkshakes & smoothies";
const NOM_COURT = "Pizzas";
const VINS = ["Vins blancs", "Vins rouges"];
const net = (texte) => (texte || "").replace(/\s+/g, " ").trim();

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
const boite = (b) => `${Math.round(b.left)}→${Math.round(b.right)}`;

/** La rangée du bas tient : les deux boutons sont dans le volet de gauche,
 * de même largeur, sans se recouvrir ; le mot « J'envoie » et chaque
 * compteur sont entiers dans le bouton d'envoi ; rien ne dépasse du bouton
 * d'envoi ni ne s'y recouvre ; un nom de famille n'est jamais affiché à
 * moitié sans points de suspension. `familles` : les noms attendus sur le
 * bouton, dans l'ordre (aucun au-delà de deux familles : un seul compteur,
 * `total`). `entiers` : les noms qui doivent rester écrits en entier.
 * `largeurMin` : largeur visible minimale d'un nom coupé, en pixels. La
 * rangée garde la hauteur de la première mesure du tour, et tout ce qu'elle
 * porte (flèche de retour d'Odoo comprise) reste dans le volet. */
function rangeeTient(content, { familles, total = null, entiers = [], largeurMin = 30 }) {
    return Aite.verifier(content, () => {
        const volet = document.querySelector(".product-screen .leftpane");
        const envoi = document.querySelector(".actionpad .submit-order");
        const encaisse = document.querySelector(".actionpad .pay-order-button");
        const mot = envoi?.querySelector(".aite-j-envoie");
        if (!volet || !envoi || !encaisse || !mot) {
            return "volet, « J'envoie », « J'encaisse » ou le mot introuvable";
        }
        const cadreVolet = volet.getBoundingClientRect();
        const cadre = envoi.getBoundingClientRect();
        const cadreEncaisse = encaisse.getBoundingClientRect();
        const defauts = [];
        // Les deux boutons, dans le volet, chacun à sa place.
        if (!dans(cadre, cadreVolet)) {
            defauts.push(`« J'envoie » (${boite(cadre)}) sort du volet (${boite(cadreVolet)})`);
        }
        if (!dans(cadreEncaisse, cadreVolet)) {
            defauts.push(`« J'encaisse » (${boite(cadreEncaisse)}) sort du volet (${boite(cadreVolet)})`);
        }
        if (seCroisent(cadre, cadreEncaisse)) {
            defauts.push("les deux boutons se recouvrent");
        }
        if (Math.abs(cadre.width - cadreEncaisse.width) > 2) {
            defauts.push(
                `les deux boutons n'ont plus la même largeur (${Math.round(cadre.width)} et ${Math.round(cadreEncaisse.width)})`
            );
        }
        // La rangée garde sa hauteur : le pavé de chiffres ne bouge pas.
        window.aiteHauteurDeLaRangee ??= cadre.height;
        if (Math.abs(cadre.height - window.aiteHauteurDeLaRangee) > 1 || Math.abs(cadre.height - cadreEncaisse.height) > 1) {
            defauts.push(
                `la rangée change de hauteur (« J'envoie » ${cadre.height.toFixed(1)}, « J'encaisse » ${cadreEncaisse.height.toFixed(1)}, première mesure ${window.aiteHauteurDeLaRangee.toFixed(1)})`
            );
        }
        // Tout ce que porte la rangée reste dans le volet.
        for (const el of document.querySelectorAll(".actionpad .validation > *")) {
            const b = el.getBoundingClientRect();
            if (b.width > 0 && !dans(b, cadreVolet)) {
                defauts.push(`un élément de la rangée (${boite(b)}) sort du volet (${boite(cadreVolet)})`);
            }
        }
        // Le mot, entier dans le bouton.
        if (net(mot.textContent) !== "J'envoie" || !dans(boiteDuTexte(mot), cadre) || mot.scrollWidth > mot.clientWidth + 1) {
            defauts.push("le mot « J'envoie » n'est pas entier dans le bouton");
        }
        // Les familles et leurs compteurs.
        const lignes = [...envoi.querySelectorAll(":scope > div > div")].filter((ligne) => ligne.querySelector("label"));
        const noms = lignes.map((ligne) => net(ligne.querySelector("label").textContent));
        if (JSON.stringify([...noms].sort()) !== JSON.stringify([...familles].sort())) {
            defauts.push(`familles écrites : ${JSON.stringify(noms)}, attendues : ${JSON.stringify(familles)}`);
        }
        const boites = [["le mot", boiteDuTexte(mot)]];
        for (const ligne of lignes) {
            const [nom, compteur] = ligne.querySelectorAll("label");
            const libelle = net(nom.textContent);
            const cadreNom = nom.getBoundingClientRect();
            const cadreCompteur = compteur.getBoundingClientRect();
            boites.push([`le nom « ${libelle} »`, cadreNom], [`le compteur de « ${libelle} »`, cadreCompteur]);
            if (!dans(cadreCompteur, cadre) || !dans(boiteDuTexte(compteur), cadreCompteur) || !cadreCompteur.width) {
                defauts.push(`le compteur de « ${libelle} » (${boite(cadreCompteur)}) n'est pas entier dans le bouton (${boite(cadre)})`);
            }
            if (!dans(cadreNom, cadre)) {
                defauts.push(`le nom « ${libelle} » (${boite(cadreNom)}) sort du bouton (${boite(cadre)})`);
            }
            const coupe = nom.scrollWidth > nom.clientWidth;
            const style = getComputedStyle(nom);
            if (coupe && !(style.textOverflow === "ellipsis" && style.overflow === "hidden" && cadreNom.width >= largeurMin)) {
                defauts.push(
                    `le nom « ${libelle} » est coupé sans points de suspension, ou ne se lit plus (${Math.round(cadreNom.width)} px, au moins ${largeurMin} attendus)`
                );
            }
            if (coupe && entiers.includes(libelle)) {
                defauts.push(`le nom « ${libelle} » devait rester entier`);
            }
        }
        // Au-delà de deux familles : un seul compteur, le nombre d'articles.
        const elTotal = envoi.querySelector(".aite-total-a-envoyer");
        if (total === null ? Boolean(elTotal) : net(elTotal?.textContent) !== String(total)) {
            defauts.push(`compteur unique : « ${net(elTotal?.textContent)} », attendu : « ${total ?? "aucun"} »`);
        }
        if (elTotal) {
            boites.push(["le compteur unique", elTotal.getBoundingClientRect()]);
            if (!dans(elTotal.getBoundingClientRect(), cadre)) {
                defauts.push("le compteur unique sort du bouton");
            }
        }
        // Rien ne dépasse du bouton d'envoi, rien ne s'y recouvre.
        const dehors = [...envoi.querySelectorAll("*")].filter((el) => {
            const b = el.getBoundingClientRect();
            return b.width > 0 && !dans(b, cadre);
        });
        if (dehors.length) {
            defauts.push(`${dehors.length} élément(s) du bouton d'envoi en dépassent`);
        }
        if (envoi.scrollWidth > envoi.clientWidth + 1 || envoi.scrollHeight > envoi.clientHeight + 1) {
            defauts.push("le contenu du bouton d'envoi déborde");
        }
        for (let i = 0; i < boites.length; i++) {
            for (let j = i + 1; j < boites.length; j++) {
                if (seCroisent(boites[i][1], boites[j][1])) {
                    defauts.push(`${boites[i][0]} et ${boites[j][0]} se recouvrent`);
                }
            }
            if (seCroisent(boites[i][1], cadreEncaisse)) {
                defauts.push(`${boites[i][0]} passe sur « J'encaisse »`);
            }
        }
        return !defauts.length || defauts.join(" ; ");
    });
}

function etapes(largeur) {
    return [
        ...Aite.planVerrouille(),
        Aite.verifier(`la fenêtre fait ${largeur} pixels de large`, () => window.innerWidth === largeur || `${window.innerWidth} px`),
        FloorScreen.clickTable("5"),
        ...Aite.taperCode("1111"),
        ...Aite.personnes(2),
        ...Aite.ecranCommande(),
        // Une famille au nom long, seule.
        ProductScreen.clickDisplayedProduct("Soda orange"),
        { content: "« J'envoie » est écrit", trigger: ".actionpad .submit-order .aite-j-envoie:visible" },
        Aite.verifier("une famille à envoyer", () => posmodel.categoryCount.length === 1 || posmodel.categoryCount.length),
        // À 1 024 pixels, il perd au plus quelques lettres ; à 1 280, aucune.
        rangeeTient("nom long seul : la rangée du bas tient", {
            familles: [NOM_LONG],
            largeurMin: 120,
            entiers: largeur >= 1280 ? [NOM_LONG] : [],
        }),
        // Avec une seconde famille, au nom court : elle reste écrite en entier.
        ProductScreen.clickDisplayedProduct("Pizza Reine"),
        Aite.verifier("deux familles à envoyer", () => posmodel.categoryCount.length === 2 || posmodel.categoryCount.length),
        rangeeTient("nom long et nom court : la rangée du bas tient", {
            familles: [NOM_LONG, NOM_COURT],
            entiers: [NOM_COURT],
            largeurMin: 120,
        }),
        // Douze sodas : un compteur à deux chiffres reste entier.
        ...Array.from({ length: 11 }, () => ProductScreen.clickDisplayedProduct("Soda orange")),
        Aite.verifier("douze sodas à envoyer", () => {
            const soda = posmodel.categoryCount.find((ligne) => ligne.name === NOM_LONG);
            return soda?.count === 12 || soda?.count;
        }),
        rangeeTient("compteur à deux chiffres : la rangée du bas tient", {
            familles: [NOM_LONG, NOM_COURT],
            entiers: [NOM_COURT],
            largeurMin: 110,
        }),
        // Trois familles : le mot et un seul compteur, comme avant.
        ProductScreen.clickDisplayedProduct("Poisson braisé"),
        Aite.verifier("trois familles à envoyer", () => posmodel.categoryCount.length === 3 || posmodel.categoryCount.length),
        rangeeTient("trois familles : le mot et un seul compteur, la rangée du bas tient", { familles: [], total: 14 }),
        Aite.jEnvoie(),
        ...Aite.planVerrouille(),
        Aite.notificationQuiCommencePar("Envoyé"),
        Aite.tableOccupee("5"),
        // Deux familles qui commencent pareil : écrites en entier, sinon le
        // serveur lit deux fois « Vins … ».
        FloorScreen.clickTable("5"),
        ...Aite.taperCode("1111"),
        ...Aite.ecranCommande(),
        rangeeTient("plus rien à envoyer : la rangée du bas tient", { familles: [] }),
        ProductScreen.clickDisplayedProduct("Vin blanc sec"),
        ProductScreen.clickDisplayedProduct("Vin rouge"),
        Aite.verifier("deux familles à envoyer", () => posmodel.categoryCount.length === 2 || posmodel.categoryCount.length),
        rangeeTient("« Vins blancs » et « Vins rouges » : écrits en entier", { familles: VINS, entiers: VINS }),
        Aite.jEnvoie(),
        ...Aite.planVerrouille(),
        // Le nom le plus long de la carte : coupé par des points de
        // suspension, mais l'essentiel se lit.
        FloorScreen.clickTable("5"),
        ...Aite.taperCode("1111"),
        ...Aite.ecranCommande(),
        ProductScreen.clickDisplayedProduct("Jus d'ananas"),
        Aite.verifier("une famille à envoyer", () => posmodel.categoryCount.length === 1 || posmodel.categoryCount.length),
        rangeeTient("le nom le plus long de la carte : la rangée du bas tient", {
            familles: [NOM_TRES_LONG],
            largeurMin: 120,
        }),
        // À 1 024 pixels seulement : à 1 280, selon la police du système, ce
        // nom peut tenir en entier.
        Aite.verifier("le nom le plus long est coupé par des points de suspension", () => {
            const nom = document.querySelector(".actionpad .submit-order label.text-truncate");
            return largeur >= 1280 || nom.scrollWidth > nom.clientWidth || `${nom.clientWidth} / ${nom.scrollWidth}`;
        }),
        Aite.jEnvoie(),
        ...Aite.planVerrouille(),
        Aite.tableOccupee("5"),
    ].flat();
}

/** Après un « Retour » depuis l'écran de paiement, avec la flèche de retour
 * qu'Odoo laisse dans la rangée : une famille au nom court reste écrite en
 * entier, et la rangée reste dans le volet. */
function etapesRetourDuPaiement(largeur) {
    return [
        ...Aite.planVerrouille(),
        Aite.verifier(`la fenêtre fait ${largeur} pixels de large`, () => window.innerWidth === largeur || `${window.innerWidth} px`),
        // Awa ouvre la table 5 et envoie une pizza.
        FloorScreen.clickTable("5"),
        ...Aite.taperCode("1111"),
        ...Aite.personnes(2),
        ...Aite.ecranCommande(),
        ProductScreen.clickDisplayedProduct("Pizza Reine"),
        rangeeTient("avant le paiement : la rangée du bas tient", { familles: [NOM_COURT], entiers: [NOM_COURT] }),
        Aite.jEnvoie(),
        ...Aite.planVerrouille(),
        // Carine va à l'écran de paiement, puis revient à la commande.
        FloorScreen.clickTable("5"),
        ...Aite.taperCode("3333"),
        ...Aite.ecranCommande(),
        Aite.jEncaisse(),
        PaymentScreen.isShown(),
        { content: "« Retour » de l'écran de paiement", trigger: ".payment-screen .back-button", run: "click" },
        ...Aite.ecranCommande(),
        // Une famille au nom court : écrite en entier, comme avant le paiement.
        ProductScreen.clickDisplayedProduct("Pizza Reine"),
        Aite.verifier("une famille à envoyer", () => posmodel.categoryCount.length === 1 || posmodel.categoryCount.length),
        rangeeTient("après le retour du paiement, nom court : la rangée du bas tient", {
            familles: [NOM_COURT],
            entiers: [NOM_COURT],
        }),
        // Avec une famille au nom long : elle seule est coupée, et se lit.
        ProductScreen.clickDisplayedProduct("Soda orange"),
        Aite.verifier("deux familles à envoyer", () => posmodel.categoryCount.length === 2 || posmodel.categoryCount.length),
        rangeeTient("après le retour du paiement, nom long et nom court : la rangée du bas tient", {
            familles: [NOM_LONG, NOM_COURT],
            entiers: [NOM_COURT],
            largeurMin: 90,
        }),
        Aite.jEnvoie(),
        ...Aite.planVerrouille(),
        Aite.notificationQuiCommencePar("Envoyé"),
        Aite.tableOccupee("5"),
    ].flat();
}

registry.category("web_tour.tours").add("AiteEnvoiNomLong1024Tour", { steps: () => etapes(1024) });
registry.category("web_tour.tours").add("AiteEnvoiNomLong1280Tour", { steps: () => etapes(1280) });
registry.category("web_tour.tours").add("AiteEnvoiRetourPaiement1024Tour", { steps: () => etapesRetourDuPaiement(1024) });
