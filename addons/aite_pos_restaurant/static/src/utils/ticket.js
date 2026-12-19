/** La société en tête du ticket de caisse (18.0.1.0.23), sans dépendance :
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
 *   rechargée) : rien ne change ;
 * - rien en double avec l'en-tête personnalisé de la caisse
 *   (`receipt_header`) : quand il dit déjà le NIU (« NIU : … ») ou le RC
 *   (« RC : … », « RCCM : … »), ou leur numéro, le ticket n'imprime pas en
 *   plus la ligne du numéro fiscal ou du RC de la société (`enteteDit`, même
 *   règle que `plan_societe.entete_dit` d'aite_resto_messager). */

/** Espace insécable avant « : » (comme dans messages.js). */
const ESP = "\u00a0";

/** Les mots qui, dans l'en-tête, disent le numéro (« RCCM » : le nom OHADA
 * du registre du commerce). */
const MOTS = { niu: ["NIU"], rc: ["RC", "RCCM"] };
/** Un numéro plus court n'est pas cherché tel quel dans l'en-tête. */
const LONGUEUR_MINI = 5;

/** Sans espaces ni ponctuation, en majuscules. */
function compact(texte) {
    return String(texte || "").toUpperCase().replace(/[^0-9A-Z]+/g, "");
}

/** L'en-tête du ticket `entete` dit-il déjà le NIU (`cle` « niu ») ou le RC
 * (« rc ») : le mot entier (pas dans un autre mot), ou le numéro `valeur`
 * lui-même (comparés sans espaces ni ponctuation) ? */
export function enteteDit(entete, cle, valeur = "") {
    const texte = String(entete || "");
    if (!texte) {
        return false;
    }
    for (const mot of MOTS[cle] || []) {
        if (new RegExp(`(^|[^0-9A-Za-z])${mot}(?![0-9A-Za-z])`, "i").test(texte)) {
            return true;
        }
    }
    const numero = compact(valeur);
    return numero.length >= LONGUEUR_MINI && compact(texte).includes(numero);
}

/** Imprimer la ligne du numéro fiscal de la société (« NIU : … » ou le
 * texte d'Odoo) ? Pas sans numéro, ni quand l'en-tête le dit déjà. */
export function numeroFiscalAImprimer(company, entete) {
    const numero = String(company?.vat || "").trim();
    return Boolean(numero) && !enteteDit(entete, "niu", numero);
}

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

/** « RC : RC/DLA/2020/B/123 » quand le registre du commerce est rempli et
 * que l'en-tête de la caisse (`entete`) ne le dit pas déjà, sinon "". */
export function texteRc(company, entete = "") {
    const numero = String(company?.company_registry || "").trim();
    return numero && !enteteDit(entete, "rc", numero) ? `RC${ESP}: ${numero}` : "";
}

/** Imprimer le logo ? Non quand la société n'a pas de vrai logo. */
export function logoAImprimer(company) {
    return company?.uses_default_logo !== true;
}
