/** La société en tête du ticket de caisse (18.0.1.0.22), sans dépendance :
 * essayé tel quel avec Node.js (tests/restaurant/test_ticket_js.py).
 *
 * - au Cameroun, le numéro fiscal de la société (`vat`, le « N° TVA »
 *   d'Odoo) est le NIU : Odoo imprime « N° TVA : … » (le pays n'a pas de
 *   libellé propre, `vat_label` vide) ; le ticket dit « NIU : … ». Un pays
 *   qui a son libellé (`vat_label`) garde celui d'Odoo ;
 * - le registre du commerce (`company_registry`), quand il est rempli :
 *   « RC : … » (Odoo ne l'imprime pas) ;
 * - le logo : pas imprimé quand la société n'a pas de vrai logo
 *   (`uses_default_logo` d'Odoo : aucun logo, ou le logo d'exemple « Your
 *   logo » posé à la création de la base). Champ absent (caisse pas encore
 *   rechargée) : rien ne change. */

/** Espace insécable avant « : » (comme dans messages.js). */
const ESP = "\u00a0";

/** Le code du pays de la société (« CM »), ou celui de son pays fiscal. */
function codePays(company) {
    return String(
        company?.country_id?.code || company?.account_fiscal_country_id?.code || ""
    ).toUpperCase();
}

/** « NIU : M012345678901A » pour une société du Cameroun qui a un numéro et
 * dont le pays n'a pas de libellé propre ; sinon null (texte d'Odoo). */
export function texteNiu(company) {
    const numero = String(company?.vat || "").trim();
    if (!numero || company?.country_id?.vat_label || codePays(company) !== "CM") {
        return null;
    }
    return `NIU${ESP}: ${numero}`;
}

/** « RC : RC/DLA/2020/B/123 » quand le registre du commerce est rempli,
 * sinon "". */
export function texteRc(company) {
    const numero = String(company?.company_registry || "").trim();
    return numero ? `RC${ESP}: ${numero}` : "";
}

/** Imprimer le logo ? Non quand la société n'a pas de vrai logo. */
export function logoAImprimer(company) {
    return company?.uses_default_logo !== true;
}
