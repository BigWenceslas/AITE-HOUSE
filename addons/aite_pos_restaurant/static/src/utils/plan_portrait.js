/** Le dessin portrait du plan de salle (demande du Messager : tablette tenue
 * en portrait, « trop d'espace vide et les tables sont trop petites »).
 *
 * Fonctions pures, sans Odoo : la caisse (overrides/floor_screen.js) les
 * appelle avec les tables et la salle chargées (models/restaurant_table.py).
 *
 * Une salle a un dessin portrait utilisable quand TOUTES ses tables
 * affichées :
 * - ont une place portrait (largeur et hauteur positives, gauche et haut
 *   positifs ou nuls) ;
 * - sont encore à leur place paysage de référence (`aite_portrait_ref`, à un
 *   demi-pixel près) : une table déplacée ou redimensionnée dans « Modifier
 *   le plan » n'y est plus, sa place portrait ne dit plus rien ;
 * - ne sont réunies à aucune autre table (Odoo dessine une table réunie
 *   d'après sa table mère, en paysage) ;
 * - ne se chevauchent pas en portrait.
 * Sinon, toute la salle garde le dessin paysage, mis à l'échelle comme
 * avant : une table ajoutée ou déplacée par le client n'est jamais cachée
 * ni posée sur une autre. */

/** Écart toléré entre la place paysage du moment et la référence (pixels). */
export const TOLERANCE_REFERENCE = 0.5;

/** « 8;16;150;41 » → [8, 16, 150, 41] ; `null` si illisible. */
export function lireReference(reference) {
    if (!reference || typeof reference !== "string") {
        return null;
    }
    const valeurs = reference.split(";").map((v) => parseFloat(v));
    return valeurs.length === 4 && valeurs.every((v) => Number.isFinite(v)) ? valeurs : null;
}

/** La place portrait de la table `{x, y, largeur, hauteur}`, ou `null` si
 * elle n'en a pas, ou plus (déplacée, redimensionnée, réunie). `table` :
 * l'enregistrement restaurant.table de la caisse (ou un objet qui a les
 * mêmes champs). */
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
        reference.some((valeur, i) => !(Math.abs((paysage[i] || 0) - valeur) <= TOLERANCE_REFERENCE))
    ) {
        return null;
    }
    return { x, y, largeur, hauteur };
}

/** Deux places se recouvrent (un bord commun ne compte pas). */
export function seChevauchent(a, b) {
    return a.x < b.x + b.largeur && b.x < a.x + a.largeur && a.y < b.y + b.hauteur && b.y < a.y + a.hauteur;
}

/** Les places portrait des `tables` (Map table → place), ou `null` si la salle
 * n'a pas de dessin portrait utilisable : une table sans place portrait
 * (ou qui n'y est plus), ou deux tables qui se chevauchent. Une salle sans
 * table n'en a pas. */
export function placesPortrait(tables) {
    if (!tables?.length) {
        return null;
    }
    const places = new Map();
    for (const table of tables) {
        const place = placePortrait(table);
        if (!place) {
            return null;
        }
        places.set(table, place);
    }
    const liste = [...places.values()];
    for (let i = 0; i < liste.length; i++) {
        for (let j = i + 1; j < liste.length; j++) {
            if (seChevauchent(liste[i], liste[j])) {
                return null;
            }
        }
    }
    return places;
}

/** Vrai quand la place du plan est plus haute que large : la tablette est
 * tenue en portrait (ou la fenêtre est étroite et haute). */
export function zoneEnPortrait(largeur, hauteur) {
    return largeur > 0 && hauteur > largeur;
}
