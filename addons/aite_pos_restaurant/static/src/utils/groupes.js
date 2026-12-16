/** Plusieurs groupes sur une même table : les règles pures (demande du
 * Messager : « sur une table, deux groupes qui consomment et peuvent avoir
 * deux factures séparées »).
 *
 * Le premier groupe est l'addition de la table (« 12 »). Un autre groupe est
 * une addition sans table, nommée « 12B », « 12C », « 12D », qui garde sa
 * table dans `aite_table_groupe_id`.
 *
 * Ce fichier ne dépend de rien : ses fonctions sont jouées telles quelles par
 * le tour de règle `AiteRegleNomDuGroupeTour`. */

/** Quatre groupes au plus par table : l'addition de la table et trois
 * autres (« 12 », « 12B », « 12C », « 12D »). */
export const GROUPES_MAXIMUM = 4;

/** Le nom du groupe (ou de la part divisée) suivant pour `base` (« 12 »),
 * d'après les noms des additions ouvertes : `base` suivi de la lettre qui
 * vient après la plus grande lettre déjà prise, sinon « B ». Rend `null`
 * après « Z ».
 *
 * Seuls comptent les noms faits de `base` et d'UNE lettre de B à Z : « 12 »
 * et « 13 » ne sont jamais pris pour des suites de « 1 », ni « 105 » pour
 * une suite de « 10 ». La règle d'Odoo (« Diviser l'addition ») garde, elle,
 * tout nom dont « tout sauf le dernier caractère » vaut `base` : avec la
 * table 13 ouverte, la part de la table 1 s'y appelait « 14 ». */
export function nomDuGroupeSuivant(base, nomsOuverts = []) {
    const racine = String(base ?? "");
    let derniere = "A";
    for (const nom of nomsOuverts) {
        const texte = String(nom ?? "");
        if (texte.length !== racine.length + 1 || !texte.startsWith(racine)) {
            continue;
        }
        const lettre = texte[texte.length - 1];
        if (lettre >= "B" && lettre <= "Z" && lettre > derniere) {
            derniere = lettre;
        }
    }
    if (derniere === "Z") {
        return null;
    }
    return `${racine}${String.fromCharCode(derniere.charCodeAt(0) + 1)}`;
}

/** Le texte de la pastille du plan : « ×2 », « ×3 », « ×4 » ; rien pour une
 * table à un seul groupe (elle se comporte comme avant). */
export function pastilleDesGroupes(nombre) {
    return nombre >= 2 ? `×${nombre}` : "";
}
