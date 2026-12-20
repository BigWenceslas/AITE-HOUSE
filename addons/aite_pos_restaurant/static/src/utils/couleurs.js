/** Une couleur par envoi (demande du Messager du 19/12/2026 : « Il faut aussi
 * séparer les couleurs. Quand je clique sur J'envoie, la couleur change à
 * chaque fois, pour qu'on sache qu'il y a une nouvelle commande » ; où : « sur
 * le plan des tables » ; comment : « une couleur par envoi »).
 *
 * Le numéro du dernier envoi de chaque addition (`aite_numero_envoi`) est
 * tenu par le serveur seul (models/pos_order.py) et arrive sur toutes les
 * tablettes avec l'addition. Une table prend le plus grand numéro de ses
 * additions ouvertes (la table et ses groupes « 12B ») ; la couleur suit ce
 * numéro (même règle que `regles.couleur_envoi`, testée sans Odoo) :
 * - 0 : ouverte, rien d'envoyé (blanche, contour en tirets) ;
 * - 1 à 6 : la couleur du 1er… 6e envoi, puis la palette reboucle.
 * Une table libre (ou payée) reste grise : la couleur ne s'applique qu'aux
 * tables occupées. */

/** La palette, dans l'ordre des envois (mêmes valeurs que
 * `regles.PALETTE_ENVOIS` et restaurant.scss) : Okabe et Ito, lisible par les
 * daltoniens, dans l'ordre qui écarte le plus deux couleurs qui se suivent.
 * `texte` : la couleur du numéro écrit dessus. */
export const PALETTE_ENVOIS = [
    { nom: "bleu", fond: "#0072B2", texte: "#FFFFFF" },
    { nom: "rose", fond: "#CC79A7", texte: "#212529" },
    { nom: "jaune", fond: "#F0E442", texte: "#212529" },
    { nom: "vert", fond: "#009E73", texte: "#212529" },
    { nom: "vermillon", fond: "#D55E00", texte: "#FFFFFF" },
    { nom: "ciel", fond: "#56B4E9", texte: "#212529" },
];

function entier(valeur) {
    const n = Math.trunc(Number(valeur) || 0);
    return Number.isFinite(n) ? n : 0;
}

/** Le numéro d'envoi d'une table : le plus grand de ses additions ouvertes
 * (`numeros` : leurs `aite_numero_envoi`, 0 ou vide pour une addition sans
 * envoi). */
export function numeroDeLaTable(numeros) {
    return Math.max(0, ...(numeros || []).map(entier));
}

/** La couleur d'un numéro d'envoi : 0 (rien d'envoyé), puis 1 à 6, qui
 * reboucle (7e envoi : 1). */
export function couleurEnvoi(numero) {
    const n = entier(numero);
    if (n < 1) {
        return 0;
    }
    return ((n - 1) % PALETTE_ENVOIS.length) + 1;
}
