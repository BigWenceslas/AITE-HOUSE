/** Garder l'employé identifié (demande du Messager du 19/12/2026 : « pour le
 * code des serveurs et caissières, on doit pouvoir configurer le délai
 * d'inactivité, car en pratique entrer le code à chaque fois est un peu
 * lourd »).
 *
 * Un réglage par caisse, en minutes (`pos.config.aite_delai_identification`,
 * Point de Vente → Configuration → Paramètres, « Garder l'employé identifié
 * (minutes sans activité) ») :
 * - 0 (d'office) : rien ne change. Le plan est toujours verrouillé, toucher
 *   une table demande le code, et après 5 minutes sans toucher l'écran la
 *   caisse revient au plan verrouillé ;
 * - N (1 à `DELAI_IDENTIFICATION_MAX`) : après un code juste, l'employé
 *   reste identifié sur CETTE tablette. Le retour au plan ne le fait plus
 *   oublier : son nom et le cadenas « Verrouiller » sont sur le plan, et
 *   toucher une table, « Commandes » ou un numéro ne redemande pas le code.
 *   Un seul délai d'inactivité : après N minutes sans toucher l'écran, la
 *   caisse revient au plan VERROUILLÉ (il remplace les 5 minutes) ;
 * - une identification gardée (le code n'a pas été tapé depuis le dernier
 *   retour au plan) ne donne aucun geste de responsable (niveau chef de
 *   salle et au-dessus : annuler ce qui est parti, espèces, fermer la caisse,
 *   rembourser, ardoise, prix…) : le code est redemandé pour ces gestes.
 *
 * Fonctions pures, sans Odoo : la caisse (store/pos_store.js) les appelle ;
 * elles sont aussi essayées telles quelles, hors d'Odoo, par
 * tests/restaurant/test_identification_js.py. Même règle que
 * `regles.minutes_gardees` et `regles.geste_de_responsable` (Python). */

/** Le plus long délai accepté par le réglage (minutes). */
export const DELAI_IDENTIFICATION_MAX = 30;

/** Le retour au plan verrouillé sans activité quand rien n'est gardé
 * (`regles.DELAI_RETOUR_PLAN`, secondes). */
export const RETOUR_PLAN_PAR_DEFAUT = 300;

/** Le réglage lu en minutes entières, entre 0 et `DELAI_IDENTIFICATION_MAX` :
 * vide, illisible ou négatif → 0 (rien n'est gardé) ; trop grand → le
 * maximum (le serveur le refuse déjà). */
export function minutesGardees(valeur) {
    const minutes = Math.floor(Number(valeur));
    if (!Number.isFinite(minutes) || minutes <= 0) {
        return 0;
    }
    return Math.min(minutes, DELAI_IDENTIFICATION_MAX);
}

/** Le délai d'inactivité de la caisse, en millisecondes : les minutes
 * gardées s'il y en a, sinon le retour au plan d'avant (`retourPlan`,
 * secondes, 5 minutes d'office). */
export function delaiInactivite(valeur, retourPlan = RETOUR_PLAN_PAR_DEFAUT) {
    const minutes = minutesGardees(valeur);
    if (minutes) {
        return minutes * 60 * 1000;
    }
    const secondes = Number(retourPlan) > 0 ? Number(retourPlan) : RETOUR_PLAN_PAR_DEFAUT;
    return secondes * 1000;
}

/** Vrai si le geste demande un responsable : son niveau requis est celui de
 * `niveauResponsable` (chef de salle) ou au-dessus. Un geste inconnu compte
 * comme un geste de responsable (le doute ne donne aucun droit). */
export function gesteDeResponsable(geste, droits, niveaux, niveauResponsable) {
    const requis = (droits || {})[geste];
    const rang = (niveaux || []).indexOf(requis);
    const seuil = (niveaux || []).indexOf(niveauResponsable);
    if (rang < 0 || seuil < 0) {
        return true;
    }
    return rang >= seuil;
}

/** Toucher une table depuis le plan demande-t-il le code ? Oui si personne
 * n'est identifié ou si rien n'est gardé (réglage à 0). */
export function codeAuToucher(valeur, employe) {
    return !employe || !minutesGardees(valeur);
}
