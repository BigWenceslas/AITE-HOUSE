/** Le dessin portrait du plan de salle (demande du Messager : tablette tenue
 * en portrait, « trop d'espace vide et les tables sont trop petites »).
 *
 * Fonctions pures, sans Odoo : la caisse (overrides/floor_screen.js) les
 * appelle avec les tables et la salle chargées (models/restaurant_table.py).
 * Elles sont aussi essayées telles quelles, hors d'Odoo, par
 * tests/restaurant/test_plan_portrait_js.py.
 *
 * Une salle a un dessin portrait utilisable quand TOUTES ses tables
 * affichées :
 * - ont une place portrait (largeur et hauteur positives, gauche et haut
 *   positifs ou nuls) ;
 * - sont encore dans la salle et à la place paysage de leur référence
 *   (`aite_portrait_ref`, « gauche;haut;largeur;hauteur;salle »), à
 *   TOLERANCE_REFERENCE pixels près : une table glissée de quelques pixels
 *   dans « Modifier le plan » garde sa place portrait ; une table vraiment
 *   déplacée, agrandie ou passée dans une autre salle, non (sa place
 *   portrait ne dit plus rien) ;
 * - ne sont réunies à aucune autre table (Odoo dessine une table réunie
 *   d'après sa table mère, en paysage) ;
 * - ne se chevauchent pas en portrait.
 * Sinon, toute la salle garde le dessin paysage, mis à l'échelle comme
 * avant : une table ajoutée ou déplacée par le client n'est jamais cachée
 * ni posée sur une autre ; `causePaysage` dit pourquoi (la caisse l'écrit
 * sous le plan). La même règle, côté serveur :
 * restaurant_table.py, `aite_portrait_valide`. */

/** Écart toléré entre la place paysage du moment et la référence, sur
 * chacune des quatre valeurs (pixels du dessin paysage). Le même que
 * TOLERANCE_PORTRAIT côté serveur. */
export const TOLERANCE_REFERENCE = 10;

/** « 8;16;150;41;1 » → { place: [8, 16, 150, 41], salle: 1 } ; `null` si
 * illisible. */
export function lireReference(reference) {
    if (!reference || typeof reference !== "string") {
        return null;
    }
    const valeurs = reference.split(";").map((v) => Number(v));
    if (valeurs.length !== 5 || !valeurs.every((v) => Number.isFinite(v))) {
        return null;
    }
    return { place: valeurs.slice(0, 4), salle: Math.trunc(valeurs[4]) };
}

/** L'identifiant de la salle d'une table (enregistrement de la caisse : un
 * enregistrement lié ; ou un nombre). */
function salleDe(table) {
    const salle = table.floor_id;
    return (typeof salle === "object" ? salle?.id : salle) || 0;
}

/** La place portrait de la table `{x, y, largeur, hauteur}`, ou `null` si
 * elle n'en a pas, ou plus (déplacée, redimensionnée, changée de salle,
 * réunie). `table` : l'enregistrement restaurant.table de la caisse (ou un
 * objet qui a les mêmes champs). */
export function placePortrait(table) {
    if (!table || table.parent_id) {
        return null;
    }
    const largeur = table.aite_portrait_largeur || 0;
    const hauteur = table.aite_portrait_hauteur || 0;
    const x = table.aite_portrait_x || 0;
    const y = table.aite_portrait_y || 0;
    if (!(largeur > 0 && hauteur > 0 && x >= 0 && y >= 0)) {
        return null;
    }
    const reference = lireReference(table.aite_portrait_ref);
    const paysage = [table.position_h, table.position_v, table.width, table.height];
    if (
        !reference ||
        reference.salle !== salleDe(table) ||
        reference.place.some((valeur, i) => !(Math.abs((paysage[i] || 0) - valeur) <= TOLERANCE_REFERENCE))
    ) {
        return null;
    }
    return { x, y, largeur, hauteur };
}

/** Deux places se recouvrent (un bord commun ne compte pas). */
export function seChevauchent(a, b) {
    return a.x < b.x + b.largeur && b.x < a.x + a.largeur && a.y < b.y + b.hauteur && b.y < a.y + a.hauteur;
}

/** Pourquoi la salle n'a pas de dessin portrait utilisable : `null` si elle
 * en a un ; sinon `{ sansPlace: [tables], chevauchement: [table, table] ou
 * null }` (`sansPlace` : les tables sans place portrait, ou qui n'y sont
 * plus ; `chevauchement` : les deux premières tables qui se recouvrent en
 * portrait). Une salle sans table n'en a pas : `{ sansPlace: [],
 * chevauchement: null }`. */
export function causePaysage(tables) {
    if (!tables?.length) {
        return { sansPlace: [], chevauchement: null };
    }
    const places = [];
    const sansPlace = [];
    for (const table of tables) {
        const place = placePortrait(table);
        if (place) {
            places.push([table, place]);
        } else {
            sansPlace.push(table);
        }
    }
    if (sansPlace.length) {
        return { sansPlace, chevauchement: null };
    }
    for (let i = 0; i < places.length; i++) {
        for (let j = i + 1; j < places.length; j++) {
            if (seChevauchent(places[i][1], places[j][1])) {
                return { sansPlace, chevauchement: [places[i][0], places[j][0]] };
            }
        }
    }
    return null;
}

/** Les places portrait des `tables` (Map table → place), ou `null` si la salle
 * n'a pas de dessin portrait utilisable (`causePaysage` dit pourquoi). */
export function placesPortrait(tables) {
    if (!tables?.length || causePaysage(tables)) {
        return null;
    }
    return new Map(tables.map((table) => [table, placePortrait(table)]));
}

/** Vrai quand la place du plan est plus haute que large : la tablette est
 * tenue en portrait (ou la fenêtre est étroite et haute). */
export function zoneEnPortrait(largeur, hauteur) {
    return largeur > 0 && hauteur > largeur;
}

/** La phrase écrite sous le plan quand la salle a un dessin portrait
 * (cadre posé) mais s'affiche en paysage sur un écran plus haut que large :
 * elle nomme la cause, pour que le responsable la corrige (`cause` : rendu
 * par `causePaysage` ; `numero` : le numéro d'une table). */
export function phrasePaysage(cause, numero = (table) => table.table_number) {
    if (!cause) {
        return "";
    }
    if (cause.chevauchement) {
        const [a, b] = cause.chevauchement.map(numero);
        return (
            `Plan affiché en largeur\u00a0: les tables ${a} et ${b} se recouvrent sur le dessin ` +
            "portrait. Prévenez le responsable."
        );
    }
    if (!cause.sansPlace.length) {
        return "";
    }
    const numeros = cause.sansPlace.map(numero).sort((a, b) => a - b);
    const liste =
        numeros.length > 4 ? `${numeros.slice(0, 4).join(", ")}…` : numeros.join(", ");
    const une = numeros.length === 1;
    return (
        `Plan affiché en largeur\u00a0: ${une ? "la table" : "les tables"} ${liste} ` +
        `${une ? "n'a" : "n'ont"} pas de place sur le dessin portrait (` +
        `${une ? "ajoutée, déplacée ou agrandie" : "ajoutées, déplacées ou agrandies"} ` +
        "dans «\u00a0Modifier le plan\u00a0»). Prévenez le responsable."
    );
}
