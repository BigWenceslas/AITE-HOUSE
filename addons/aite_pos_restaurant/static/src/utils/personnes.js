/** Le nombre de personnes d'une table, selon sa salle (demande du Messager du
 * 19/12/2026 : « Les tables à emporter doivent-elles demander le nombre de
 * personnes ? Non c'est pas nécessaire. »).
 *
 * Chaque salle porte la case « Demander le nombre de personnes »
 * (`aite_demander_personnes`, cochée d'office ; models/restaurant_table.py,
 * envoyée à la caisse). Décochée, la caisse n'ouvre jamais l'étape
 * « personnes » pour une table de cette salle, l'addition s'ouvre à
 * `PERSONNES_SANS_QUESTION`, le bouton du nombre de personnes n'y est montré
 * que pour corriger une addition venue d'ailleurs avec plus d'une personne,
 * et le ticket n'imprime pas « Invités ».
 *
 * Fonctions pures, sans Odoo : la caisse (store/pos_store.js) les appelle
 * avec ses tables et ses additions ; elles sont aussi essayées telles
 * quelles, hors d'Odoo, par tests/restaurant/test_personnes_js.py. */

/** Le nombre de personnes d'une table ouverte dans une salle qui ne le
 * demande pas : 1, la place de la table (les tables à emporter du Messager
 * ont une place chacune). Pas 0 : 0 personne est la marque d'une vente sans
 * table ou d'une part « 12B » (« Personnes et tables » la compterait comme
 * une vente sans table, et non comme une table), pos_restaurant remet 1 à
 * toute addition à 0 au chargement, le serveur ramène à 1 une table arrivée
 * à 0 (avec une note sur l'addition) et ne pose l'heure d'ouverture — d'où
 * part l'alerte orange — que dès 1 personne. */
export const PERSONNES_SANS_QUESTION = 1;

/** La table de tête : une table réunie à une autre suit sa table mère (Odoo
 * 18 : `parent_id`, éventuellement sur plusieurs niveaux). */
export function tableDeTete(table) {
    let tete = table || null;
    for (let tour = 0; tete?.parent_id && tour < 20; tour++) {
        tete = tete.parent_id;
    }
    return tete;
}

/** Vrai si la salle de la table demande le nombre de personnes. Faux
 * seulement quand la case de sa salle est décochée. Sans table (numéro tapé
 * qui n'est pas sur le plan), sans salle connue, ou quand la salle n'a pas
 * encore le réglage (poste qui n'a pas rechargé depuis la mise à niveau) : la
 * question est posée, comme avant. */
export function salleDemandePersonnes(table) {
    return tableDeTete(table)?.floor_id?.aite_demander_personnes !== false;
}

/** Le bouton « {p} personnes » de l'écran de commande est montré : pour une
 * table d'une salle qui demande le nombre de personnes, ou pour une addition
 * sans table qui a des personnes (numéro tapé) ; jamais pour une vente sans
 * table ou une part (0 personne). Pour une table d'une salle qui ne le
 * demande pas : seulement quand l'addition a plus de
 * `PERSONNES_SANS_QUESTION` personne — venue d'une autre salle par
 * « Déplacer ou réunir », ou ouverte avant que la case ne soit décochée —,
 * pour pouvoir la corriger ; ramenée à 1, le bouton disparaît. */
export function boutonPersonnesVisible(order) {
    if (!order) {
        return false;
    }
    if (order.table_id) {
        return (
            salleDemandePersonnes(order.table_id) ||
            (order.customer_count || 0) > PERSONNES_SANS_QUESTION
        );
    }
    return Boolean(order.customer_count);
}

/** Le nombre de personnes imprimé dans l'en-tête du ticket d'Odoo
 * (« Table 300, Invités : 1 ») : 0 — l'en-tête n'en dit alors rien — pour
 * une table d'une salle qui ne demande pas le nombre de personnes, le nombre
 * de l'addition sinon. Le nombre enregistré ne change pas. */
export function personnesDuTicket(table, nombre) {
    return table && !salleDemandePersonnes(table) ? 0 : nombre;
}

/** L'étape « personnes » d'une table libre `table` : son titre (`titre`)
 * quand sa salle demande le nombre de personnes, sinon le nombre d'office
 * (`PERSONNES_SANS_QUESTION`), que la fenêtre du code reprend sans ouvrir
 * l'étape. */
export function etapeDeLaTable(table, titre) {
    return salleDemandePersonnes(table) ? titre : PERSONNES_SANS_QUESTION;
}
