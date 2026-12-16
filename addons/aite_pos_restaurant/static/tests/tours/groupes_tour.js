/* global posmodel, odoo */
/** Plusieurs groupes sur une même table (demande du Messager : « sur une
 * table, deux groupes qui consomment et peuvent avoir deux factures
 * séparées »).
 *
 * Le premier groupe est l'addition de la table (« 4 »). Un autre groupe est
 * une addition sans table, nommée « 4B » (« 4C », « 4D »), qui garde sa
 * table dans `aite_table_groupe_id`. Les tours jouent, sur la table 4 :
 * - l'ouverture d'un second groupe (« Actions » → « Nouveau groupe à cette
 *   table »), avec le compte des touches ;
 * - le retour sur la table : aucune fenêtre de plus s'il n'y a qu'un groupe,
 *   la fenêtre « Table 4 — quel groupe ? » s'il y en a deux ;
 * - le bon, l'addition et l'encaissement d'un groupe ;
 * - le plan (pastille « ×2 », pastille rouge, couleur, légende) ;
 * - les corrections (groupe vide, réunion, déplacement, R32, R33) ;
 * - la table d'un collègue, le réglage décoché, le rechargement, un autre
 *   poste, la fermeture de la caisse, la division ;
 * - la règle du nom, seule (`utils/groupes.js`).
 *
 * Une étape par touche dans les gestes mesurés (comme parcours_tour.js) :
 * la mesure est écrite dans le journal du test (« AiteGroupes — … »).
 *
 * Comme les autres tours, ce fichier n'importe aucun module de la caisse :
 * il est aussi chargé dans la gestion. */
import * as Chrome from "@point_of_sale/../tests/tours/utils/chrome_util";
import * as Dialog from "@point_of_sale/../tests/tours/utils/dialog_util";
import * as NumberPopup from "@point_of_sale/../tests/tours/utils/number_popup_util";
import * as ProductScreen from "@point_of_sale/../tests/tours/utils/product_screen_util";
import * as PaymentScreen from "@point_of_sale/../tests/tours/utils/payment_screen_util";
import * as FloorScreen from "@pos_restaurant/../tests/tours/utils/floor_screen_util";
import * as SplitBillScreen from "@pos_restaurant/../tests/tours/utils/split_bill_screen_util";
import * as Aite from "@aite_pos_restaurant/../tests/tours/aite_util";
import { registry } from "@web/core/registry";

const ACTIONS = ".modal .control-buttons-modal";
const FENETRE = ".modal:not(.o_inactive_modal) .aite-groupes-popup";

function net(texte) {
    return (texte || "").replace(/\s+/g, " ").trim();
}

// ----------------------------------------------------------------------
// Le compte des touches (même règle que parcours_tour.js)
// ----------------------------------------------------------------------

/** Un morceau de geste qui coûte `touches` touches à l'écran. */
function touche(touches, ...etapes) {
    return { touches, etapes: etapes.flat() };
}

/** Des vérifications, sans aucune touche. */
function rien(...etapes) {
    return { touches: 0, etapes: etapes.flat() };
}

/** Un geste : ses morceaux, puis la mesure, comparée à `attendu` (la
 * spécification des groupes, partie 3.2). Le compte déclaré de chaque
 * morceau est contrôlé contre les clics réellement joués. */
function geste(nom, attendu, morceaux) {
    const touches = morceaux.reduce((somme, m) => somme + m.touches, 0);
    const ecarts = morceaux
        .map((m) => {
            // Les étapes réservées au téléphone ne jouent pas sur la tablette.
            const joues = m.etapes.filter(
                (e) =>
                    e.run === "click" &&
                    !(e.isActive?.includes("mobile") && !e.isActive.includes("desktop"))
            ).length;
            return joues === m.touches
                ? null
                : `${nom} : ${joues} clic(s) joué(s) pour ${m.touches} déclaré(s)`;
        })
        .filter(Boolean);
    const mesure = `AiteGroupes — ${nom} : ${touches} touche(s), attendu : ${attendu}`;
    return [
        ...ecarts.map((ecart) => ({
            content: `compte des touches : ${ecart}`,
            trigger: "body",
            run() {
                throw new Error(ecart);
            },
        })),
        ...morceaux.flatMap((m) => m.etapes),
        {
            content: mesure,
            trigger: "body",
            run() {
                console.log(mesure);
                if (touches !== attendu) {
                    throw new Error(`${nom} : ${touches} touches au lieu de ${attendu}`);
                }
            },
        },
    ];
}

// ----------------------------------------------------------------------
// Les étapes des groupes
// ----------------------------------------------------------------------

/** La table `numero` sur le plan (numéro exact : « 1 » n'est pas « 13 »). */
function tableDuPlan(numero) {
    return [...document.querySelectorAll(".floor-screen .floor-map .table")].find(
        (el) => el.querySelector(".label")?.textContent.trim() === String(numero)
    );
}

/** Toucher la table, taper son code (1 + 4 touches). */
function tableEtCode(table, code) {
    return [touche(1, FloorScreen.clickTable(table)), touche(code.length, Aite.taperCode(code))];
}

/** Une table libre ouverte par `code` : personnes, produits, « J'envoie ». */
function tableEnvoyee(table, code, personnes, produits) {
    return [
        FloorScreen.clickTable(table),
        ...Aite.taperCode(code),
        ...Aite.personnes(personnes),
        ...Aite.ecranCommande(),
        ...produits.map((produit) => ProductScreen.clickDisplayedProduct(produit)),
        Aite.jEnvoie(),
        ...Aite.planVerrouille(),
    ].flat();
}

/** « Actions » → « Nouveau groupe à cette table » : 2 touches. */
function nouveauGroupe() {
    return [
        Aite.ouvrirActions(),
        {
            content: "« Nouveau groupe à cette table »",
            trigger: `${ACTIONS} .aite-nouveau-groupe-btn`,
            run: "click",
        },
    ];
}

/** L'addition affichée est le groupe `nom` de la table `numero` : sans
 * table, liée à sa table, 0 personne. */
function groupeCourant(nom, numero) {
    return Aite.verifier(`le groupe « ${nom} » est affiché`, () => {
        const order = posmodel.get_order();
        const lu = {
            nom: order?.floating_order_name,
            table: order?.table_id?.table_number,
            groupe: order?.aite_table_groupe_id?.table_number,
            personnes: order?.customer_count,
        };
        return (
            (lu.nom === nom &&
                lu.table === undefined &&
                String(lu.groupe) === String(numero) &&
                !lu.personnes &&
                posmodel.aiteEstUnGroupe(order)) ||
            JSON.stringify(lu)
        );
    });
}

/** L'addition affichée est celle de la table `numero` (pas un groupe). */
function tableCourante(numero) {
    return Aite.verifier(`l'addition de la table ${numero} est affichée`, () => {
        const order = posmodel.get_order();
        return (
            (String(order?.table_id?.table_number) === String(numero) &&
                !posmodel.aiteEstUnGroupe(order)) ||
            `table ${order?.table_id?.table_number}, nom ${order?.floating_order_name}`
        );
    });
}

/** Les produits de l'addition affichée, triés. */
function produitsAffiches(attendus) {
    return Aite.verifier(`produits affichés : ${attendus.join(", ")}`, () => {
        const lus = (posmodel.get_order()?.lines || [])
            .filter((l) => l.get_quantity() > 0)
            .map((l) => l.get_product().name)
            .sort();
        return JSON.stringify(lus) === JSON.stringify([...attendus].sort()) || JSON.stringify(lus);
    });
}

/** La fenêtre « Table {numero} — quel groupe ? » avec exactement les
 * boutons `noms`, dans l'ordre ; `contenus` : pour un nom, les morceaux que
 * son bouton doit porter. */
function fenetreDesGroupes(numero, noms, contenus = {}) {
    return [
        { content: "la fenêtre du choix du groupe", trigger: `${FENETRE} .aite-groupe` },
        Aite.verifier("le titre et les boutons de la fenêtre du choix", () => {
            const titre = net(document.querySelector(`${FENETRE} .aite-code-titre`)?.textContent);
            const attendu = net(Aite.titre("quelGroupe", numero)());
            const boutons = [...document.querySelectorAll(`${FENETRE} [data-aite-groupe]`)];
            const lus = boutons.map((b) => b.dataset.aiteGroupe);
            if (titre !== attendu) {
                return `titre ${JSON.stringify(titre)}`;
            }
            if (JSON.stringify(lus) !== JSON.stringify(noms)) {
                return `boutons ${JSON.stringify(lus)}`;
            }
            for (const [nom, morceaux] of Object.entries(contenus)) {
                const texte = net(boutons.find((b) => b.dataset.aiteGroupe === nom)?.textContent);
                const manque = morceaux.find((morceau) => !texte.includes(net(morceau)));
                if (manque) {
                    return `bouton ${nom} sans « ${manque} » : ${texte}`;
                }
            }
            return Boolean(document.querySelector(`${FENETRE} .aite-code-retour`)) || "pas de « Retour »";
        }),
    ];
}

function choisirGroupe(nom) {
    return {
        content: `toucher le groupe « ${nom} »`,
        trigger: `${FENETRE} [data-aite-groupe="${nom}"]`,
        run: "click",
    };
}

function retourDesGroupes() {
    return { content: "« Retour »", trigger: `${FENETRE} .aite-code-retour`, run: "click" };
}

function pasDeFenetreDesGroupes() {
    return {
        content: "aucune fenêtre du choix du groupe",
        trigger: "body:not(:has(.aite-groupes-popup))",
    };
}

/** La pastille des groupes de la table `numero` : « ×2 », ou rien (""). */
function pastille(numero, attendu) {
    return Aite.verifier(`pastille des groupes de la table ${numero} : « ${attendu} »`, () => {
        const el = tableDuPlan(numero);
        if (!el) {
            return "table absente du plan";
        }
        const pastilles = [...el.querySelectorAll(".aite-groupes")].map((p) => p.textContent.trim());
        return pastilles.join("|") === attendu || JSON.stringify(pastilles);
    });
}

/** La pastille rouge d'Odoo (produits pas encore envoyés) de la table
 * `numero` : `attendu`, ou rien (""). */
function pastilleRouge(numero, attendu) {
    return Aite.verifier(`pastille rouge de la table ${numero} : « ${attendu} »`, () => {
        const el = tableDuPlan(numero);
        const lu = el?.querySelector(".order-count")?.textContent.trim() || "";
        return lu === attendu || JSON.stringify(lu);
    });
}

/** La légende du plan, avec ou sans la ligne des groupes. */
function legende(avecGroupes) {
    return Aite.verifier(`la légende ${avecGroupes ? "avec" : "sans"} les groupes`, () => {
        const attendu = Aite.texte("legende", posmodel.config.aite_delai_alerte, avecGroupes)();
        const lu = document.querySelector(".floor-screen .aite-legende")?.textContent;
        return net(lu) === net(attendu) || JSON.stringify(lu);
    });
}

/** « Espèces », « Valider ». */
function especesValider() {
    return [
        rien(PaymentScreen.isShown()),
        touche(1, PaymentScreen.clickPaymentMethod("Cash")),
        touche(1, PaymentScreen.clickValidate()),
    ];
}

/** La table 4 ouverte par Awa (2 personnes, Coca-Cola, envoyé), puis son
 * second groupe « 4B » (`produits`, envoyé) : retour au plan verrouillé. */
function tableEtSecondGroupe(produits = ["Water"]) {
    return [
        ...tableEnvoyee("4", "1111", "2", ["Coca-Cola"]),
        FloorScreen.clickTable("4"),
        ...Aite.taperCode("1111"),
        ...Aite.ecranCommande(),
        ...nouveauGroupe(),
        ...Aite.ecranCommande(),
        groupeCourant("4B", 4),
        ...produits.map((produit) => ProductScreen.clickDisplayedProduct(produit)),
        Aite.jEnvoie(),
        ...Aite.planVerrouille(),
        pastille("4", "×2"),
    ].flat();
}

/** Toucher la table 4, taper `code`, toucher le groupe `nom` dans la
 * fenêtre de choix. */
function ouvrirLeGroupe(code, nom) {
    return [
        FloorScreen.clickTable("4"),
        ...Aite.taperCode(code),
        ...fenetreDesGroupes("4", ["4", "4B"]),
        choisirGroupe(nom),
        ...Aite.ecranCommande(),
        nom === "4" ? tableCourante(4) : groupeCourant(nom, 4),
    ].flat();
}

// ----------------------------------------------------------------------
// Ouvrir un second groupe
// ----------------------------------------------------------------------

registry.category("web_tour.tours").add("AiteGroupeOuvrirTour", {
    steps: () =>
        [
            ...Aite.planVerrouille(),
            legende(true),
            ...tableEnvoyee("4", "1111", "2", ["Coca-Cola"]),
            pastille("4", ""),
            ...geste("Serveur — ouvrir un second groupe depuis le plan et envoyer (n = 1)", 8 + 1, [
                ...tableEtCode("4", "1111"),
                rien(...Aite.ecranCommande(), Aite.identifie("Awa"), tableCourante(4)),
                touche(2, nouveauGroupe()),
                rien(
                    ...Aite.ecranCommande(),
                    Aite.notification(Aite.texte("groupeOuvert", "4B")),
                    groupeCourant("4B", 4),
                    Aite.identifie("Awa"),
                    Aite.etatCommande("Table 4B"),
                    Aite.verifier("le groupe : sa clé, son origine, son serveur, pas de table", () => {
                        const order = posmodel.get_order();
                        const table = posmodel.models["restaurant.table"].find(
                            (t) => t.table_number === 4
                        );
                        const premiere = table.getOrder();
                        const lu = {
                            cle: order.aite_groupe_uuid === order.uuid,
                            origine: order.aite_origine_uuid === premiere?.uuid,
                            serveur: order.aite_ouverte_par_id?.name,
                            choisie: posmodel.selectedTable?.table_number,
                            vide: order.lines.length === 0,
                            enregistree: typeof order.id === "number",
                        };
                        return (
                            (lu.cle &&
                                lu.origine &&
                                lu.serveur === "Awa" &&
                                lu.choisie === undefined &&
                                lu.vide &&
                                !lu.enregistree) ||
                            JSON.stringify(lu)
                        );
                    }),
                    Aite.verifier(
                        "pas de bouton « personnes » sur un groupe",
                        () => !document.querySelector(".control-buttons .aite-personnes-btn")
                    )
                ),
                touche(1, ProductScreen.clickDisplayedProduct("Water")),
                touche(1, Aite.jEnvoie()),
                rien(...Aite.planVerrouille()),
            ]),
            pastille("4", "×2"),
            Aite.couleurDeLaTable(4, "vert"),
            Aite.verifier("les deux additions de la table 4 sur ce poste", () => {
                const table = posmodel.models["restaurant.table"].find((t) => t.table_number === 4);
                const noms = posmodel
                    .aiteGroupesDeLaTable(table)
                    .map((o) => String(posmodel.aiteNomAddition(o)));
                return noms.join(",") === "4,4B" || noms.join(",");
            }),
        ].flat(),
});

/** Réglage coché, un seul groupe : rien ne change, ni fenêtre ni touche de
 * plus (6 + n pour ajouter à sa table et envoyer, comme avant). */
registry.category("web_tour.tours").add("AiteGroupeSansFenetreTour", {
    steps: () =>
        [
            ...Aite.planVerrouille(),
            ...tableEnvoyee("4", "1111", "2", ["Coca-Cola"]),
            pastille("4", ""),
            ...geste("Serveur — ajouter à sa table et envoyer (n = 1), un seul groupe", 6 + 1, [
                ...tableEtCode("4", "1111"),
                rien(
                    pasDeFenetreDesGroupes(),
                    Aite.pasDePopupPersonnes(),
                    ...Aite.ecranCommande(),
                    Aite.identifie("Awa"),
                    tableCourante(4)
                ),
                touche(1, ProductScreen.clickDisplayedProduct("Water")),
                touche(1, Aite.jEnvoie()),
                rien(...Aite.planVerrouille()),
            ]),
            pastille("4", ""),
        ].flat(),
});

// ----------------------------------------------------------------------
// Revenir sur une table de deux groupes
// ----------------------------------------------------------------------

registry.category("web_tour.tours").add("AiteGroupeChoixTour", {
    steps: () =>
        [
            ...Aite.planVerrouille(),
            ...tableEtSecondGroupe(),
            ...geste("Serveur — revenir sur une table de deux groupes", 6, [
                ...tableEtCode("4", "1111"),
                rien(
                    ...fenetreDesGroupes("4", ["4", "4B"], {
                        4: [Aite.texte("table", "4")(), "Coca-Cola"],
                        "4B": [Aite.texte("table", "4B")(), "Water"],
                    }),
                    Aite.verifier("le détail d'un bouton : « 1 article · montant »", () => {
                        const bouton = document.querySelector(`${FENETRE} [data-aite-groupe="4B"]`);
                        const detail = net(bouton?.querySelector(".aite-groupe-detail")?.textContent);
                        const table = posmodel.models["restaurant.table"].find(
                            (t) => t.table_number === 4
                        );
                        const groupe = posmodel.aiteGroupesDeLaTable(table)[1];
                        const attendu = net(
                            Aite.texte(
                                "groupeDetail",
                                1,
                                posmodel.env.utils.formatCurrency(groupe.get_total_with_tax())
                            )()
                        );
                        return detail === attendu || `${detail} ≠ ${attendu}`;
                    }),
                    Aite.personneIdentifiee()
                ),
                touche(1, choisirGroupe("4B")),
                rien(...Aite.ecranCommande(), groupeCourant("4B", 4), Aite.identifie("Awa")),
            ]),
            produitsAffiches(["Water"]),
            ProductScreen.clickDisplayedProduct("Minute Maid"),
            Aite.jEnvoie(),
            ...Aite.planVerrouille(),
            // Le premier groupe : l'addition de la table.
            ...ouvrirLeGroupe("1111", "4"),
            produitsAffiches(["Coca-Cola"]),
            Chrome.clickPlanButton(),
            ...Aite.planVerrouille(),
            // « Retour » : rien ne s'ouvre, personne n'est identifié.
            FloorScreen.clickTable("4"),
            ...Aite.taperCode("1111"),
            ...fenetreDesGroupes("4", ["4", "4B"]),
            retourDesGroupes(),
            pasDeFenetreDesGroupes(),
            Aite.pasDePopupCode(),
            ...Aite.planVerrouille(),
            pastille("4", "×2"),
        ].flat(),
});

function tableDuSelecteur(numero) {
    return [Aite.boutonTable(), ...NumberPopup.enterValue(numero), Dialog.confirm()].flat();
}

/** Depuis l'écran de commande (bouton « Table » de la barre) : la même
 * fenêtre, sans code. */
registry.category("web_tour.tours").add("AiteGroupeChoixCommandeTour", {
    steps: () =>
        [
            ...Aite.planVerrouille(),
            ...tableEtSecondGroupe(),
            // Awa ouvre la table 5 et y saisit un produit.
            FloorScreen.clickTable("5"),
            ...Aite.taperCode("1111"),
            ...Aite.personnes("3"),
            ...Aite.ecranCommande(),
            ProductScreen.clickDisplayedProduct("Coca-Cola"),
            // « Table », « 4 » : la fenêtre de choix, sans code.
            ...tableDuSelecteur("4"),
            ...fenetreDesGroupes("4", ["4", "4B"]),
            { content: "aucun code demandé", trigger: "body:not(:has(.aite-code-pave))" },
            choisirGroupe("4B"),
            ...Aite.ecranCommande(),
            groupeCourant("4B", 4),
            Aite.identifie("Awa"),
            produitsAffiches(["Water"]),
            // « Retour » : on reste sur l'addition en cours.
            ...tableDuSelecteur("4"),
            ...fenetreDesGroupes("4", ["4", "4B"]),
            retourDesGroupes(),
            pasDeFenetreDesGroupes(),
            ...Aite.ecranCommande(),
            groupeCourant("4B", 4),
            Aite.identifie("Awa"),
            // Le premier groupe, par le même chemin.
            ...tableDuSelecteur("4"),
            ...fenetreDesGroupes("4", ["4", "4B"]),
            choisirGroupe("4"),
            ...Aite.ecranCommande(),
            tableCourante(4),
            produitsAffiches(["Coca-Cola"]),
            Chrome.clickPlanButton(),
            ...Aite.planVerrouille(),
        ].flat(),
});

// ----------------------------------------------------------------------
// Le bon, l'addition, l'encaissement d'un groupe
// ----------------------------------------------------------------------

/** Les imprimantes de préparation remplacées par des imprimantes qui
 * gardent le texte de chaque bon (comme bons_tour.js). */
function imprimantesSimulees() {
    return Aite.verifier("les imprimantes de préparation simulées", () => {
        window.aiteBons = {};
        const noms = [];
        for (const imprimante of posmodel.unwatched.printers) {
            const nom = imprimante.config.name;
            noms.push(nom);
            window.aiteBons[nom] = [];
            imprimante.printReceipt = async (el) => {
                window.aiteBons[nom].push(net(el.textContent));
                return { successful: true };
            };
        }
        return noms.sort().join(",") === "Bar,Cuisine" || `imprimantes : ${noms}`;
    });
}

/** L'imprimante `nom` a reçu exactement un bon, que `test` accepte. */
function unBon(nom, test) {
    return Aite.verifier(`un bon sur « ${nom} »`, () => {
        const recus = window.aiteBons[nom] || [];
        if (recus.length !== 1) {
            return `${recus.length} bon(s) : ${JSON.stringify(recus)}`;
        }
        const resultat = test(recus[0]);
        if (resultat !== true) {
            return `${resultat} — ${recus[0]}`;
        }
        window.aiteBons[nom] = [];
        return true;
    });
}

registry.category("web_tour.tours").add("AiteGroupeBonTour", {
    steps: () =>
        [
            ...Aite.planVerrouille(),
            imprimantesSimulees(),
            FloorScreen.clickTable("4"),
            ...Aite.taperCode("1111"),
            ...Aite.personnes("2"),
            ...Aite.ecranCommande(),
            ProductScreen.clickDisplayedProduct("Coca-Cola"),
            Aite.jEnvoie(),
            ...Aite.planVerrouille(),
            unBon("Bar", (bon) =>
                (bon.includes(net(Aite.texte("table", "4")())) && !bon.includes("4B")) ||
                "le bon de la table 4"
            ),
            FloorScreen.clickTable("4"),
            ...Aite.taperCode("1111"),
            ...Aite.ecranCommande(),
            ...nouveauGroupe(),
            ...Aite.ecranCommande(),
            groupeCourant("4B", 4),
            ProductScreen.clickDisplayedProduct("Coca-Cola"),
            Aite.jEnvoie(),
            ...Aite.planVerrouille(),
            unBon("Bar", (bon) =>
                (bon.includes(net(Aite.texte("table", "4B")())) && bon.includes("Coca-Cola")) ||
                "le bon du groupe 4B"
            ),
            Aite.verifier("aucun bon en cuisine", () => !window.aiteBons.Cuisine.length),
        ].flat(),
});

/** Sur l'addition affichée, « J'envoie » n'a plus rien à envoyer. */
function rienAEnvoyer() {
    return Aite.verifier("plus rien à envoyer", () => {
        const reste = posmodel.categoryCount.map((ligne) => `${ligne.name} ${ligne.count}`);
        const bouton = document.querySelector(".actionpad .submit-order");
        return (
            (!reste.length && bouton && !bouton.classList.contains("highlight")) ||
            `reste à envoyer : ${reste.join(", ")}`
        );
    });
}

// Tout est parti au bar, puis « 4B » est réuni à sa table : rien ne repart.
// L'Odoo 18 publié avant l'été 2025 croyait le produit versé retiré, puis
// ajouté : un bon « annulé », puis un second bon du même produit.
registry.category("web_tour.tours").add("AiteGroupeReunirBonsTour", {
    steps: () =>
        [
            ...Aite.planVerrouille(),
            imprimantesSimulees(),
            ...tableEtSecondGroupe(),
            Aite.verifier("deux bons au bar avant la réunion", () => {
                const recus = window.aiteBons.Bar;
                if (recus.length !== 2) {
                    return `${recus.length} bon(s) : ${JSON.stringify(recus)}`;
                }
                window.aiteBons.Bar = [];
                return true;
            }),
            ...ouvrirLeGroupe("1111", "4B"),
            Aite.deplacer().filter((etape) => etape.run === "click"),
            FloorScreen.clickTable("4"),
            ...Aite.ecranCommande(),
            tableCourante(4),
            produitsAffiches(["Coca-Cola", "Water"]),
            rienAEnvoyer(),
            Chrome.clickPlanButton(),
            ...Aite.planVerrouille(),
            pastille("4", ""),
            pastilleRouge("4", ""),
            // Le poste relit l'addition du serveur : toujours rien à envoyer.
            FloorScreen.clickTable("4"),
            ...Aite.taperCode("1111"),
            ...Aite.ecranCommande(),
            tableCourante(4),
            rienAEnvoyer(),
            Chrome.clickPlanButton(),
            ...Aite.planVerrouille(),
            Aite.verifier("aucun bon de plus", () => {
                const recus = [...window.aiteBons.Bar, ...window.aiteBons.Cuisine];
                return !recus.length || JSON.stringify(recus);
            }),
        ].flat(),
});

/** L'en-tête du ticket d'un groupe : le mot d'Odoo pour les tables (« Table »,
 * ou « Tableau » selon la traduction de la version), puis « 4B ». */
const EN_TETE_4B = /Table(au)?\s*:?\s*4B/;

/** Une imprimante de tickets simulée, qui garde le texte de chaque ticket. */
function imprimanteDeTickets() {
    return Aite.verifier("une imprimante de tickets simulée", () => {
        window.aiteTickets = [];
        posmodel.hardwareProxy.printer = {
            printReceipt: async (el) => {
                window.aiteTickets.push(net(el.textContent));
                return { successful: true };
            },
        };
        return true;
    });
}

registry.category("web_tour.tours").add("AiteGroupeAdditionTour", {
    steps: () =>
        [
            ...Aite.planVerrouille(),
            ...tableEtSecondGroupe(),
            imprimanteDeTickets(),
            ...geste("Serveur — l'addition d'un groupe (tablette)", 7, [
                ...tableEtCode("4", "1111"),
                rien(...fenetreDesGroupes("4", ["4", "4B"])),
                touche(1, choisirGroupe("4B")),
                rien(...Aite.ecranCommande(), groupeCourant("4B", 4)),
                touche(1, {
                    content: "« Addition »",
                    trigger: ".control-buttons .aite-addition-btn:not([disabled])",
                    run: "click",
                }),
                rien(...Aite.planVerrouille()),
            ]),
            Aite.verifier("un seul ticket, celui du groupe « 4B »", () => {
                const tickets = window.aiteTickets;
                if (tickets.length !== 1) {
                    return `${tickets.length} ticket(s)`;
                }
                const ticket = tickets[0];
                return (
                    (EN_TETE_4B.test(ticket) &&
                        ticket.includes("Water") &&
                        !ticket.includes("Coca-Cola")) ||
                    ticket
                );
            }),
            // L'addition de la table : un seul ticket aussi, sans le groupe.
            Aite.verifier("les tickets sont oubliés", () => {
                window.aiteTickets = [];
                return true;
            }),
            ...ouvrirLeGroupe("1111", "4"),
            {
                content: "« Addition » sur la table",
                trigger: ".control-buttons .aite-addition-btn:not([disabled])",
                run: "click",
            },
            ...Aite.planVerrouille(),
            Aite.verifier("un seul ticket, celui de la table 4", () => {
                const tickets = window.aiteTickets;
                if (tickets.length !== 1) {
                    return `${tickets.length} ticket(s)`;
                }
                const ticket = tickets[0];
                return (
                    (ticket.includes("Coca-Cola") &&
                        !ticket.includes("Water") &&
                        !EN_TETE_4B.test(ticket)) ||
                    ticket
                );
            }),
            Aite.verifier("plus d'imprimante", () => {
                posmodel.hardwareProxy.printer = null;
                return true;
            }),
        ].flat(),
});

registry.category("web_tour.tours").add("AiteGroupePayeAvantTour", {
    steps: () =>
        [
            ...Aite.planVerrouille(),
            ...tableEtSecondGroupe(),
            ...geste("Caissière — encaisser un groupe", 9, [
                ...tableEtCode("4", "3333"),
                rien(...fenetreDesGroupes("4", ["4", "4B"])),
                touche(1, choisirGroupe("4B")),
                rien(...Aite.ecranCommande(), groupeCourant("4B", 4), Aite.identifie("Carine")),
                touche(1, Aite.jEncaisse()),
                ...especesValider(),
                rien(...Aite.planVerrouille()),
            ]),
            // La table reste occupée : il lui reste son addition.
            Aite.couleurDeLaTable(4, "vert"),
            pastille("4", ""),
            ...geste("Caissière — encaisser une table à un seul groupe", 8, [
                ...tableEtCode("4", "3333"),
                rien(
                    pasDeFenetreDesGroupes(),
                    ...Aite.ecranCommande(),
                    tableCourante(4),
                    Aite.identifie("Carine")
                ),
                touche(1, Aite.jEncaisse()),
                ...especesValider(),
                rien(...Aite.planVerrouille()),
            ]),
            Aite.couleurDeLaTable(4, "libre"),
            pastille("4", ""),
        ].flat(),
});

registry.category("web_tour.tours").add("AiteTablePayeeAvantTour", {
    steps: () =>
        [
            ...Aite.planVerrouille(),
            ...tableEtSecondGroupe(),
            // Carine encaisse l'addition de la table : « 4B » reste ouvert.
            ...ouvrirLeGroupe("3333", "4"),
            Aite.jEncaisse(),
            PaymentScreen.isShown(),
            PaymentScreen.clickPaymentMethod("Cash"),
            PaymentScreen.clickValidate(),
            ...Aite.planVerrouille(),
            // La table est encore occupée, par son seul groupe « 4B ».
            Aite.couleurDeLaTable(4, "vert"),
            pastille("4", ""),
            Aite.dureeDeLaTable(4, Aite.texte("duree", 0)),
            ...geste("Serveur — revenir sur le seul groupe resté (« 4B »)", 5, [
                ...tableEtCode("4", "1111"),
                rien(
                    Aite.pasDePopupPersonnes(),
                    pasDeFenetreDesGroupes(),
                    ...Aite.ecranCommande(),
                    groupeCourant("4B", 4),
                    Aite.identifie("Awa"),
                    produitsAffiches(["Water"])
                ),
            ]),
            ...geste("Caissière — encaisser au poste d'un serveur resté identifié (groupe)", 7, [
                touche(1, Aite.jEncaisse()),
                rien(Aite.popupCode()),
                touche(4, Aite.taperCode("3333")),
                rien(Aite.identifie("Carine")),
                ...especesValider(),
                rien(...Aite.planVerrouille()),
            ]),
            // Tout est payé : la table est libre, et redemande les personnes.
            Aite.couleurDeLaTable(4, "libre"),
            pastille("4", ""),
            FloorScreen.clickTable("4"),
            ...Aite.taperCode("1111"),
            ...Aite.popupPersonnes(Aite.titre("personnes", 4)),
            Aite.retour(),
            ...Aite.planVerrouille(),
        ].flat(),
});

// ----------------------------------------------------------------------
// Le plan
// ----------------------------------------------------------------------

registry.category("web_tour.tours").add("AiteGroupePastillesTour", {
    steps: () =>
        [
            ...Aite.planVerrouille(),
            legende(true),
            Aite.verifier("la pastille « ×2 » de la légende", () => {
                const lu = document.querySelector(".aite-legende .aite-groupes")?.textContent.trim();
                return lu === "×2" || JSON.stringify(lu);
            }),
            ...tableEnvoyee("4", "1111", "2", ["Coca-Cola"]),
            pastille("4", ""),
            pastilleRouge("4", ""),
            // Un second groupe saisi, pas envoyé : « Plan ».
            FloorScreen.clickTable("4"),
            ...Aite.taperCode("1111"),
            ...Aite.ecranCommande(),
            ...nouveauGroupe(),
            ...Aite.ecranCommande(),
            groupeCourant("4B", 4),
            ProductScreen.clickDisplayedProduct("Water"),
            ProductScreen.clickDisplayedProduct("Water"),
            Chrome.clickPlanButton(),
            ...Aite.planVerrouille(),
            pastille("4", "×2"),
            pastilleRouge("4", "2"),
            Aite.couleurDeLaTable(4, "vert"),
            pastille("5", ""),
            Aite.verifier("la pastille n'est pas un numéro de table pour les tours d'Odoo", () => {
                const el = tableDuPlan("4");
                return (
                    (el.querySelectorAll(".label").length === 1 &&
                        !el.querySelector(".aite-groupes.label")) ||
                    "la pastille porte la classe « label »"
                );
            }),
            // Envoyé : plus de pastille rouge.
            ...ouvrirLeGroupe("1111", "4B"),
            Aite.jEnvoie(),
            ...Aite.planVerrouille(),
            pastille("4", "×2"),
            pastilleRouge("4", ""),
            // Un troisième groupe : « ×3 ».
            ...ouvrirLeGroupe("1111", "4"),
            ...nouveauGroupe(),
            ...Aite.ecranCommande(),
            groupeCourant("4C", 4),
            ProductScreen.clickDisplayedProduct("Minute Maid"),
            Aite.jEnvoie(),
            ...Aite.planVerrouille(),
            pastille("4", "×3"),
        ].flat(),
});

registry.category("web_tour.tours").add("AiteGroupeVideTour", {
    steps: () =>
        [
            ...Aite.planVerrouille(),
            ...tableEnvoyee("4", "1111", "2", ["Coca-Cola"]),
            FloorScreen.clickTable("4"),
            ...Aite.taperCode("1111"),
            ...Aite.ecranCommande(),
            ...nouveauGroupe(),
            ...Aite.ecranCommande(),
            groupeCourant("4B", 4),
            ...geste("Serveur — groupe ouvert par erreur, sans produit : « Plan »", 1, [
                touche(1, Chrome.clickPlanButton()),
                rien(...Aite.planVerrouille()),
            ]),
            pastille("4", ""),
            pastilleRouge("4", ""),
            Aite.verifier("le groupe vide n'est plus sur le poste", () => {
                const restes = posmodel.models["pos.order"].filter(
                    (o) => !o.finalized && !o.table_id
                );
                return !restes.length || `${restes.length} addition(s) sans table`;
            }),
            // La table s'ouvre comme avant, sans fenêtre ; un nouveau groupe
            // s'appelle encore « 4B ».
            FloorScreen.clickTable("4"),
            ...Aite.taperCode("1111"),
            pasDeFenetreDesGroupes(),
            ...Aite.ecranCommande(),
            tableCourante(4),
            ...nouveauGroupe(),
            ...Aite.ecranCommande(),
            groupeCourant("4B", 4),
            // Quitté par le bouton « Table » : vide, il disparaît aussi.
            ...tableDuSelecteur("4"),
            pasDeFenetreDesGroupes(),
            ...Aite.ecranCommande(),
            tableCourante(4),
            Chrome.clickPlanButton(),
            ...Aite.planVerrouille(),
            pastille("4", ""),
            Aite.verifier("aucun groupe vide gardé sur le poste", () => {
                const restes = posmodel.models["pos.order"].filter(
                    (o) => !o.finalized && !o.table_id
                );
                return !restes.length || `${restes.length} addition(s) sans table`;
            }),
        ].flat(),
});

// ----------------------------------------------------------------------
// Corriger : réunir, déplacer, le maximum
// ----------------------------------------------------------------------

registry.category("web_tour.tours").add("AiteGroupeReunirTour", {
    steps: () =>
        [
            ...Aite.planVerrouille(),
            ...tableEtSecondGroupe(),
            ...ouvrirLeGroupe("1111", "4B"),
            ...geste("Serveur — réunir le groupe à sa table", 3, [
                touche(2, Aite.deplacer().filter((etape) => etape.run === "click")),
                rien(Aite.verifier("mode déplacement", () => posmodel.isOrderTransferMode)),
                touche(1, FloorScreen.clickTable("4")),
                rien(
                    pasDeFenetreDesGroupes(),
                    Aite.pasDePopupCode(),
                    Aite.pasDePopupPersonnes(),
                    ...Aite.ecranCommande(),
                    tableCourante(4),
                    Aite.identifie("Awa"),
                    produitsAffiches(["Coca-Cola", "Water"])
                ),
            ]),
            Chrome.clickPlanButton(),
            ...Aite.planVerrouille(),
            pastille("4", ""),
            Aite.couleurDeLaTable(4, "vert"),
        ].flat(),
});

// « Annuler ce groupe » : le bouton d'« Annuler la table », avec son nom sur
// un groupe. Des produits sont envoyés : code d'un chef de salle et motif,
// comme pour une table. Seul le groupe est annulé : la table reste ouverte.
registry.category("web_tour.tours").add("AiteGroupeAnnulerTour", {
    steps: () =>
        [
            ...Aite.planVerrouille(),
            ...tableEtSecondGroupe(),
            ...ouvrirLeGroupe("1111", "4B"),
            Aite.ouvrirActions(),
            { content: "les boutons d'« Actions »", trigger: ACTIONS },
            Aite.verifier("le bouton dit « Annuler ce groupe »", () => {
                const bouton = document.querySelector(`${ACTIONS} button:has(.fa-trash)`);
                const texte = bouton?.textContent.replace(/\s+/g, " ").trim();
                return texte === Aite.texte("annulerCeGroupe")() || JSON.stringify(texte);
            }),
            {
                content: "« Annuler ce groupe »",
                trigger: `${ACTIONS} button:has(.fa-trash)`,
                run: "click",
            },
            ...Aite.popupAnnulation(Aite.titre("annulerTable", "4B")),
            Aite.verifier(
                "pas de confirmation d'Odoo : une seule fenêtre",
                () => document.querySelectorAll(".modal .modal-dialog").length === 1
            ),
            ...Aite.codeAnnulation("4444"),
            ...Aite.motif(1),
            ...Aite.planVerrouille(),
            // Le groupe est parti ; la table 4 reste ouverte, sans pastille.
            pastille("4", ""),
            Aite.couleurDeLaTable(4, "vert"),
            FloorScreen.clickTable("4"),
            ...Aite.taperCode("1111"),
            pasDeFenetreDesGroupes(),
            ...Aite.ecranCommande(),
            tableCourante(4),
            produitsAffiches(["Coca-Cola"]),
            // Sur la table elle-même, le bouton garde son nom.
            Aite.ouvrirActions(),
            { content: "les boutons d'« Actions »", trigger: ACTIONS },
            Aite.verifier("le bouton dit « Annuler la table »", () => {
                const bouton = document.querySelector(`${ACTIONS} button:has(.fa-trash)`);
                const texte = bouton?.textContent.replace(/\s+/g, " ").trim();
                return texte === Aite.texte("annulerLaTable")() || JSON.stringify(texte);
            }),
            Aite.fermerFenetre(),
            Chrome.clickPlanButton(),
            ...Aite.planVerrouille(),
        ].flat(),
});

registry.category("web_tour.tours").add("AiteGroupePorteTour", {
    steps: () =>
        [
            ...Aite.planVerrouille(),
            ...tableEtSecondGroupe(),
            ...ouvrirLeGroupe("1111", "4B"),
            ...Aite.deplacer(),
            FloorScreen.clickTable("2"),
            // Une table libre : l'étape « personnes », sans code.
            ...Aite.popupPersonnes(Aite.titre("personnes", 2)),
            ...Aite.personnes("3"),
            ...Aite.ecranCommande(),
            tableCourante(2),
            Aite.identifie("Awa"),
            produitsAffiches(["Water"]),
            Chrome.clickPlanButton(),
            ...Aite.planVerrouille(),
            pastille("4", ""),
            pastille("2", ""),
            Aite.couleurDeLaTable(4, "vert"),
            Aite.couleurDeLaTable(2, "vert"),
            // La table 4 n'a plus qu'un groupe : pas de fenêtre.
            FloorScreen.clickTable("4"),
            ...Aite.taperCode("1111"),
            pasDeFenetreDesGroupes(),
            ...Aite.ecranCommande(),
            tableCourante(4),
            Chrome.clickPlanButton(),
            ...Aite.planVerrouille(),
        ].flat(),
});

registry.category("web_tour.tours").add("AiteGroupeDejaLaTour", {
    steps: () =>
        [
            ...Aite.planVerrouille(),
            ...tableEtSecondGroupe(),
            // Carine encaisse l'addition de la table : « 4B » reste seul.
            ...ouvrirLeGroupe("3333", "4"),
            Aite.jEncaisse(),
            PaymentScreen.isShown(),
            PaymentScreen.clickPaymentMethod("Cash"),
            PaymentScreen.clickValidate(),
            ...Aite.planVerrouille(),
            FloorScreen.clickTable("4"),
            ...Aite.taperCode("1111"),
            ...Aite.ecranCommande(),
            groupeCourant("4B", 4),
            // « Déplacer ou réunir » vers sa propre table : R33, rien ne bouge.
            ...Aite.deplacer(),
            FloorScreen.clickTable("4"),
            Aite.notificationDanger("R33", "4"),
            Aite.pasDePopupPersonnes(),
            ...Aite.ecranCommande(),
            groupeCourant("4B", 4),
            Aite.identifie("Awa"),
            Aite.verifier("plus de mode déplacement", () => !posmodel.isOrderTransferMode),
            produitsAffiches(["Water"]),
            Chrome.clickPlanButton(),
            ...Aite.planVerrouille(),
            Aite.couleurDeLaTable(4, "vert"),
        ].flat(),
});

registry.category("web_tour.tours").add("AiteGroupeCollegueTour", {
    steps: () =>
        [
            ...Aite.planVerrouille(),
            ...tableEtSecondGroupe(),
            // Moussa (serveur) n'a accès à aucun groupe : R4, sans fenêtre.
            FloorScreen.clickTable("4"),
            ...Aite.taperCode("2222"),
            Aite.notificationDanger("R4", "4", "Awa"),
            pasDeFenetreDesGroupes(),
            ...Aite.planVerrouille(),
            // La caissière passe : la fenêtre de choix, puis le groupe.
            ...ouvrirLeGroupe("3333", "4B"),
            Aite.identifie("Carine"),
            Chrome.clickPlanButton(),
            ...Aite.planVerrouille(),
        ].flat(),
});

registry.category("web_tour.tours").add("AiteGroupeMaximumTour", {
    steps: () =>
        [
            ...Aite.planVerrouille(),
            ...tableEnvoyee("4", "1111", "2", ["Coca-Cola"]),
            FloorScreen.clickTable("4"),
            ...Aite.taperCode("1111"),
            ...Aite.ecranCommande(),
            // « Nouveau groupe » se touche aussi depuis un groupe.
            ...["4B", "4C", "4D"].flatMap((nom) => [
                ...nouveauGroupe(),
                ...Aite.ecranCommande(),
                groupeCourant(nom, 4),
                ProductScreen.clickDisplayedProduct("Water"),
            ]),
            // Le cinquième : R32, on reste sur « 4D ».
            ...nouveauGroupe(),
            Aite.notificationDanger("R32", "4"),
            ...Aite.ecranCommande(),
            groupeCourant("4D", 4),
            Aite.jEnvoie(),
            ...Aite.planVerrouille(),
            pastille("4", "×4"),
            FloorScreen.clickTable("4"),
            ...Aite.taperCode("1111"),
            ...fenetreDesGroupes("4", ["4", "4B", "4C", "4D"]),
            choisirGroupe("4"),
            ...Aite.ecranCommande(),
            tableCourante(4),
            ...nouveauGroupe(),
            Aite.notificationDanger("R32", "4"),
            ...Aite.ecranCommande(),
            tableCourante(4),
            Chrome.clickPlanButton(),
            ...Aite.planVerrouille(),
            pastille("4", "×4"),
        ].flat(),
});

// ----------------------------------------------------------------------
// Le réglage décoché, le rechargement, un autre poste, la fermeture
// ----------------------------------------------------------------------

/** Joué après AiteGroupeOuvrirTour, la case décochée entre les deux : le
 * bouton n'est plus proposé, la légende ne parle plus des groupes, mais le
 * groupe qui existe se lit, se choisit et s'encaisse. */
registry.category("web_tour.tours").add("AiteGroupeReglageDecocheTour", {
    steps: () =>
        [
            ...Aite.planVerrouille(),
            Aite.verifier("la case est décochée", () => !posmodel.config.aite_groupes_table),
            legende(false),
            pastille("4", "×2"),
            ...ouvrirLeGroupe("3333", "4B"),
            produitsAffiches(["Water"]),
            Aite.ouvrirActions(),
            { content: "les boutons d'« Actions »", trigger: ACTIONS },
            Aite.verifier(
                "pas de « Nouveau groupe à cette table »",
                () => !document.querySelector(`${ACTIONS} .aite-nouveau-groupe-btn`)
            ),
            Aite.fermerFenetre(),
            Aite.jEncaisse(),
            PaymentScreen.isShown(),
            PaymentScreen.clickPaymentMethod("Cash"),
            PaymentScreen.clickValidate(),
            ...Aite.planVerrouille(),
            pastille("4", ""),
            Aite.couleurDeLaTable(4, "vert"),
        ].flat(),
});

registry.category("web_tour.tours").add("AiteGroupeRechargementTour", {
    steps: () =>
        [
            ...Aite.planVerrouille(),
            ...tableEtSecondGroupe(),
            Aite.rechargement({
                content: "recharger la caisse",
                trigger: "body",
                run: () => window.location.reload(),
            }),
            ...Aite.planVerrouille(),
            pastille("4", "×2"),
            Aite.couleurDeLaTable(4, "vert"),
            ...ouvrirLeGroupe("1111", "4B"),
            produitsAffiches(["Water"]),
            Aite.etatCommande("Table 4B"),
            ProductScreen.clickDisplayedProduct("Minute Maid"),
            Aite.jEnvoie(),
            ...Aite.planVerrouille(),
            pastille("4", "×2"),
        ].flat(),
});

/** La page est rechargée alors que le groupe « 4B » porte un produit qui
 * n'est pas encore parti : le groupe n'est pas encore sur le serveur, le
 * poste le relit dans sa mémoire. Il garde 0 personne (pos_restaurant remet
 * 1 personne à toute addition relue qui en a 0 : le groupe compterait alors
 * une table et une personne de trop dans les rapports). */
registry.category("web_tour.tours").add("AiteGroupeRechargeAvantEnvoiTour", {
    steps: () =>
        [
            ...Aite.planVerrouille(),
            ...tableEnvoyee("4", "1111", "2", ["Coca-Cola"]),
            FloorScreen.clickTable("4"),
            ...Aite.taperCode("1111"),
            ...Aite.ecranCommande(),
            ...nouveauGroupe(),
            ...Aite.ecranCommande(),
            groupeCourant("4B", 4),
            ProductScreen.clickDisplayedProduct("Water"),
            Aite.verifier(
                "le groupe porte un produit et n'est pas encore sur le serveur",
                () => {
                    const order = posmodel.get_order();
                    return order.lines.length === 1 && typeof order.id !== "number";
                }
            ),
            {
                // Odoo écrit l'addition dans la mémoire du poste un instant
                // après la saisie (200 ms dans les versions récentes) : une
                // personne ne recharge pas la page plus vite que cela.
                content: "le poste a écrit le groupe dans sa mémoire",
                trigger: "body",
                run: () => new Promise((resolve) => setTimeout(resolve, 1500)),
            },
            Aite.rechargement({
                content: "recharger la caisse avant l'envoi",
                trigger: "body",
                run: () => window.location.reload(),
            }),
            ...Aite.planVerrouille(),
            pastille("4", "×2"),
            ...ouvrirLeGroupe("1111", "4B"),
            produitsAffiches(["Water"]),
            Aite.verifier(
                "pas de bouton « personnes » sur le groupe relu",
                () => !document.querySelector(".control-buttons .aite-personnes-btn")
            ),
            Aite.jEnvoie(),
            ...Aite.planVerrouille(),
            pastille("4", "×2"),
        ].flat(),
});

/** Un autre poste ouvre le groupe « 4B » de la table 4 pendant que celui-ci
 * affiche la table : la requête part de ce poste sans toucher son état
 * local (deux postes ne peuvent pas être joués par un tour). */
function autrePosteOuvreUnGroupe(nom) {
    return {
        content: `un autre poste ouvre le groupe « ${nom} »`,
        trigger: "body",
        async run() {
            const premiere = posmodel.get_order();
            const table = premiere.table_id;
            const produit = posmodel.models["product.product"].find((p) => p.name === "Water");
            const uuid = crypto.randomUUID();
            const prix = produit.lst_price;
            const maintenant = luxonSql();
            const donnees = {
                uuid,
                name: `Commande ${uuid}`,
                session_id: posmodel.session.id,
                state: "draft",
                user_id: posmodel.user.id,
                employee_id: premiere.employee_id?.id || false,
                pricelist_id: posmodel.config.pricelist_id?.id || false,
                fiscal_position_id: false,
                sequence_number: 99,
                to_invoice: false,
                date_order: maintenant,
                amount_tax: 0,
                amount_total: prix,
                amount_paid: 0,
                amount_return: 0,
                last_order_preparation_change: JSON.stringify({ lines: {}, generalNote: "" }),
                access_token: crypto.randomUUID(),
                table_id: false,
                floating_order_name: nom,
                customer_count: 0,
                aite_table_groupe_id: table.id,
                aite_origine_uuid: premiere.uuid,
                aite_groupe_uuid: uuid,
                aite_ouverte_par_id: premiere.aite_ouverte_par_id?.id || false,
                lines: [
                    [
                        0,
                        0,
                        {
                            uuid: crypto.randomUUID(),
                            product_id: produit.id,
                            qty: 1,
                            price_unit: prix,
                            discount: 0,
                            tax_ids: [[6, 0, []]],
                            price_subtotal: prix,
                            price_subtotal_incl: prix,
                            full_product_name: produit.display_name,
                        },
                    ],
                ],
                payment_ids: [],
            };
            await posmodel.data.call("pos.order", "sync_from_ui", [[donnees]], {
                context: {
                    config_id: posmodel.config.id,
                    aite_employee_id: posmodel.cashier?.id || false,
                    aite_deplacement: false,
                },
            });
        },
    };
}

/** La date et l'heure, au format du serveur (UTC). */
function luxonSql() {
    return new Date().toISOString().slice(0, 19).replace("T", " ");
}

registry.category("web_tour.tours").add("AiteGroupeAutrePosteTour", {
    steps: () =>
        [
            ...Aite.planVerrouille(),
            ...tableEnvoyee("4", "1111", "2", ["Coca-Cola"]),
            FloorScreen.clickTable("4"),
            ...Aite.taperCode("1111"),
            ...Aite.ecranCommande(),
            tableCourante(4),
            autrePosteOuvreUnGroupe("4B"),
            // « Nouveau groupe » relit le serveur avant de nommer : « 4C »,
            // pas un second « 4B ».
            ...nouveauGroupe(),
            ...Aite.ecranCommande(),
            groupeCourant("4C", 4),
            Aite.notification(Aite.texte("groupeOuvert", "4C")),
            ProductScreen.clickDisplayedProduct("Minute Maid"),
            Aite.jEnvoie(),
            ...Aite.planVerrouille(),
            pastille("4", "×3"),
            FloorScreen.clickTable("4"),
            ...Aite.taperCode("1111"),
            ...fenetreDesGroupes("4", ["4", "4B", "4C"], { "4B": ["Water"], "4C": ["Minute Maid"] }),
            choisirGroupe("4B"),
            ...Aite.ecranCommande(),
            groupeCourant("4B", 4),
            produitsAffiches(["Water"]),
            Chrome.clickPlanButton(),
            ...Aite.planVerrouille(),
        ].flat(),
});

/** La notification d'Odoo « un autre poste a enregistré quelque chose »
 * arrive sur ce poste (le chemin de la vraie notification : `collect`, qui
 * relit le serveur). Une demi-seconde après, le plan doit déjà montrer la
 * pastille `attendu` sur la table `numero` : il n'attend pas le tic de sa
 * minuterie (30 secondes). */
function notificationDUnAutrePoste(numero, attendu) {
    return {
        content: `la notification d'un autre poste : « ${attendu} » sur la table ${numero}, sans attendre`,
        trigger: "body",
        async run() {
            await posmodel.deviceSync.collect({
                static_records: {},
                session_id: odoo.pos_session_id,
                login_number: odoo.login_number + 1,
            });
            await new Promise((r) => setTimeout(r, 500));
            const connus = posmodel.aiteGroupesDeLaTable(
                posmodel.models["restaurant.table"].find((t) => t.table_number === Number(numero))
            ).length;
            const pastilles = [...tableDuPlan(numero).querySelectorAll(".aite-groupes")]
                .map((p) => p.textContent.trim())
                .join("|");
            if (pastilles !== attendu) {
                throw new Error(
                    `table ${numero} : le poste connaît ${connus} groupes, le plan montre « ${pastilles} » au lieu de « ${attendu} »`
                );
            }
        },
    };
}

/** Un autre poste ouvre « 4B » ; ce poste est revenu sur le plan. Dès que la
 * notification arrive, le plan montre « ×2 » sur la table 4 (constat de
 * l'essai à deux tablettes : le groupe était connu du poste en moins d'une
 * seconde, mais la pastille n'apparaissait qu'au tic suivant de la
 * minuterie, jusqu'à 30 secondes plus tard). */
registry.category("web_tour.tours").add("AiteGroupeArriveSurLePlanTour", {
    steps: () =>
        [
            ...Aite.planVerrouille(),
            ...tableEnvoyee("4", "1111", "2", ["Coca-Cola"]),
            FloorScreen.clickTable("4"),
            ...Aite.taperCode("1111"),
            ...Aite.ecranCommande(),
            tableCourante(4),
            autrePosteOuvreUnGroupe("4B"),
            Chrome.clickPlanButton(),
            ...Aite.planVerrouille(),
            notificationDUnAutrePoste("4", "×2"),
            FloorScreen.clickTable("4"),
            ...Aite.taperCode("1111"),
            ...fenetreDesGroupes("4", ["4", "4B"], { "4B": ["Water"] }),
            choisirGroupe("4B"),
            ...Aite.ecranCommande(),
            groupeCourant("4B", 4),
            produitsAffiches(["Water"]),
            Chrome.clickPlanButton(),
            ...Aite.planVerrouille(),
        ].flat(),
});

registry.category("web_tour.tours").add("AiteGroupeFermetureTour", {
    steps: () =>
        [
            ...Aite.planVerrouille(),
            ...tableEtSecondGroupe(),
            Chrome.clickMenuButton(),
            Aite.entreeDuMenu("Close Register"),
            ...Aite.taperCode("4444"),
            {
                content: "les espèces comptées",
                trigger: ".modal .close-pos-popup .cash-input input",
                run: "edit 0",
            },
            {
                content: "« Fermer la caisse »",
                trigger: ".modal .close-pos-popup button.highlight.btn-primary",
                run: "click",
            },
            Aite.verifier("le message nomme la table et son groupe", () => {
                const corps = [...document.querySelectorAll(".modal .modal-body")].map((b) =>
                    b.textContent.trim()
                );
                const attendu = Aite.texte("tablesOuvertes", 2, "4, 4B")();
                return corps.some((c) => c === attendu) || corps.join(" | ");
            }),
            {
                content: "« Annuler ces tables »",
                trigger: ".modal:not(.o_inactive_modal) .modal-footer .btn-secondary",
                run: "click",
            },
            ...Aite.popupAnnulation(Aite.titre("annulerTables", "4, 4B")),
            Aite.pasDeCodeAnnulation(),
            { content: "« Pourquoi ? »", trigger: ".modal .aite-annulation-motifs" },
            Aite.rechargement({
                content: "« Client parti » : la table et son groupe sont annulés, la caisse se ferme",
                trigger: ".modal .aite-annulation-motifs [data-aite-motif-id]:eq(1)",
                run: "click",
            }),
            Aite.popupCode(),
            Aite.titreDeLaFenetre(Aite.titre("ouvrir")),
        ].flat(),
});

// ----------------------------------------------------------------------
// « Diviser l'addition » avec un groupe ; le nom des parts
// ----------------------------------------------------------------------

function diviser(produit) {
    return [
        Aite.ouvrirActions(),
        {
            content: "« Diviser l'addition »",
            trigger: `${ACTIONS} button:has(.fa-files-o)`,
            run: "click",
        },
        { content: "l'écran de division", trigger: ".splitbill-screen" },
        SplitBillScreen.clickOrderline(produit),
        SplitBillScreen.clickPay(),
        ...Aite.ecranCommande(),
    ].flat();
}

/** L'addition affichée est la part `nom` : sans table, pas un groupe. */
function partCourante(nom) {
    return Aite.verifier(`la part « ${nom} » est affichée`, () => {
        const order = posmodel.get_order();
        const lu = {
            nom: order?.floating_order_name,
            table: order?.table_id?.table_number,
            groupe: posmodel.aiteEstUnGroupe(order),
        };
        return (lu.nom === nom && lu.table === undefined && !lu.groupe) || JSON.stringify(lu);
    });
}

registry.category("web_tour.tours").add("AiteGroupeDiviserTour", {
    steps: () =>
        [
            ...Aite.planVerrouille(),
            ...tableEnvoyee("4", "1111", "2", ["Coca-Cola", "Water"]),
            FloorScreen.clickTable("4"),
            ...Aite.taperCode("1111"),
            ...Aite.ecranCommande(),
            ...nouveauGroupe(),
            ...Aite.ecranCommande(),
            groupeCourant("4B", 4),
            ProductScreen.clickDisplayedProduct("Water"),
            ProductScreen.clickDisplayedProduct("Minute Maid"),
            Aite.jEnvoie(),
            ...Aite.planVerrouille(),
            // Carine divise l'addition de la table : la part s'appelle « 4C ».
            ...ouvrirLeGroupe("3333", "4"),
            ...diviser("Water"),
            partCourante("4C"),
            produitsAffiches(["Water"]),
            // Une part n'est pas un groupe : la fenêtre ne la propose pas.
            ...tableDuSelecteur("4"),
            ...fenetreDesGroupes("4", ["4", "4B"]),
            choisirGroupe("4B"),
            ...Aite.ecranCommande(),
            groupeCourant("4B", 4),
            // Le groupe se divise aussi : sa part s'appelle « 4BB ».
            ...diviser("Minute Maid"),
            partCourante("4BB"),
            produitsAffiches(["Minute Maid"]),
            Chrome.clickPlanButton(),
            ...Aite.planVerrouille(),
            pastille("4", "×2"),
        ].flat(),
});

/** La règle du nom, seule (`utils/groupes.js`). */
registry.category("web_tour.tours").add("AiteRegleNomDuGroupeTour", {
    steps: () =>
        [
            ...Aite.planVerrouille(),
            Aite.verifier("la règle du nom d'un groupe", () => {
                const module = odoo.loader.modules.get("@aite_pos_restaurant/utils/groupes");
                if (!module?.nomDuGroupeSuivant) {
                    return "pas de règle « nomDuGroupeSuivant »";
                }
                const { nomDuGroupeSuivant, pastilleDesGroupes, GROUPES_MAXIMUM } = module;
                const alphabet = "BCDEFGHIJKLMNOPQRSTUVWXYZ".split("").map((l) => `12${l}`);
                const cas = [
                    [["12", []], "12B"],
                    [["12", ["12"]], "12B"],
                    [["12", ["12", "12B"]], "12C"],
                    [["12", ["12C"]], "12D"],
                    [["12", ["12B", "12D"]], "12E"],
                    [["1", ["12", "13"]], "1B"],
                    [["10", ["105"]], "10B"],
                    [["12", ["12BB", "12b", "12 B"]], "12B"],
                    [["12B", ["12", "12B", "12C"]], "12BB"],
                    [["12B", ["12BB"]], "12BC"],
                    [["12", alphabet], null],
                    [[12, ["12B"]], "12C"],
                ];
                for (const [[base, noms], attendu] of cas) {
                    const lu = nomDuGroupeSuivant(base, noms);
                    if (lu !== attendu) {
                        return `(${base}, ${JSON.stringify(noms)}) → ${lu} au lieu de ${attendu}`;
                    }
                }
                const pastilles = [0, 1, 2, 3, 4].map((n) => pastilleDesGroupes(n)).join("|");
                if (pastilles !== "||×2|×3|×4") {
                    return `pastilles ${pastilles}`;
                }
                return GROUPES_MAXIMUM === 4 || `maximum ${GROUPES_MAXIMUM}`;
            }),
        ].flat(),
});

/** Le nom d'une part divisée : la table 1 divisée pendant que la table 13
 * est ouverte donne « 1B » (Odoo seul la nommait « 14 », le numéro d'une
 * autre table). */
registry.category("web_tour.tours").add("AitePartTable1Tour", {
    steps: () =>
        [
            ...Aite.planVerrouille(),
            FloorScreen.clickFloor("Second Floor"),
            ...tableEnvoyee("13", "1111", "2", ["Coca-Cola"]),
            FloorScreen.clickFloor("Second Floor"),
            {
                content: "toucher la table 1 (pas la 13)",
                trigger:
                    '.floor-map .table:has(.label:contains("1")):not(:has(.label:contains("13")))',
                run: "click",
            },
            ...Aite.taperCode("1111"),
            ...Aite.personnes("2"),
            ...Aite.ecranCommande(),
            tableCourante(1),
            ProductScreen.clickDisplayedProduct("Coca-Cola"),
            ProductScreen.clickDisplayedProduct("Water"),
            Aite.jEnvoie(),
            ...Aite.planVerrouille(),
            FloorScreen.clickFloor("Second Floor"),
            {
                content: "toucher la table 1 (pas la 13)",
                trigger:
                    '.floor-map .table:has(.label:contains("1")):not(:has(.label:contains("13")))',
                run: "click",
            },
            ...Aite.taperCode("3333"),
            ...Aite.ecranCommande(),
            tableCourante(1),
            ...diviser("Water"),
            partCourante("1B"),
            produitsAffiches(["Water"]),
            Aite.jEncaisse(),
            PaymentScreen.isShown(),
            PaymentScreen.clickPaymentMethod("Cash"),
            PaymentScreen.clickValidate(),
            // La part payée, retour à l'addition de la table 1.
            ...Aite.ecranCommande(),
            tableCourante(1),
            Chrome.clickPlanButton(),
            ...Aite.planVerrouille(),
        ].flat(),
});
