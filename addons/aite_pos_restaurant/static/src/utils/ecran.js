/** L'écran de l'appareil : téléphone ou tablette, plein écran (18.0.1.0.19,
 * tablette du Messager : Lenovo Tab 3 8 Plus, 8 pouces, Chrome sur
 * Android 7).
 *
 * Odoo choisit la liste des tables au lieu du plan dessiné quand la FENÊTRE
 * fait moins de 992 pixels de large, une seule fois au chargement. La
 * tablette du Messager laisse 960 × 430 points à la page (960 × 600 en plein
 * écran) : elle passait en liste, en paysage comme en portrait. En mode, la
 * caisse décide par l'ÉCRAN de l'appareil (`window.screen`), qui ne dépend
 * ni des barres d'Android et de Chrome, ni de l'orientation. */

/** Petit côté de l'écran, en points CSS, sous lequel l'appareil est un
 * téléphone. Les téléphones ont de 320 à 440 points de petit côté (iPhone SE
 * 375, Pixel 412, grands iPhone 430 à 440, Galaxy Z Fold replié 344) ; les
 * plus petites tablettes en ont 600 (tablettes de 7 et 8 pouces, dont celle
 * du Messager : 1 920 × 1 200 pixels à 2 pixels par point). 480 laisse
 * 40 points au-dessus du plus grand téléphone, et garde la tablette du
 * Messager en plan jusqu'à une « Taille d'affichage » d'Android agrandie de
 * 25 % (600 / 1,25 = 480) : au-delà, elle passerait en liste. Consigne de
 * mise en service : laisser la taille d'affichage de la tablette par
 * défaut. */
export const PETIT_COTE_TELEPHONE = 480;

/** Le plan dessiné grandit au plus d'une fois et demie : au-delà, sur un
 * grand écran, un plan de quelques tables deviendrait une affiche. */
export const ECHELLE_MAX = 1.5;

/** Sous cette échelle, la durée n'est plus écrite dans les tables du plan :
 * à 0,48 (tablette du Messager avec ses barres, avant le plein écran), une
 * table de 150 × 41 pixels ne fait plus que 72 × 20 points, et le numéro, la
 * pastille rouge et « ×2 » y prennent toute la place à une taille lisible.
 * La couleur dit toujours l'état de la table. */
export const ECHELLE_SANS_DUREE = 0.5;

/** Sous l'échelle ECHELLE_SANS_DUREE, une table haute (numéro au-dessus,
 * durée dessous) qui garde à l'écran au moins cette hauteur, en points,
 * garde sa durée (18.0.1.0.20) : numéro de 13 points et durée de 11 points
 * l'un sous l'autre y tiennent. */
export const HAUTEUR_DUREE = 40;

/** Vrai pour un téléphone : un écran de moins de 480 points de petit côté,
 * à pointeur tactile. Le pointeur protège l'ordinateur à la souris : avec un
 * zoom du navigateur ou du système très fort, son écran peut compter moins
 * de 480 points de haut, et le manager perdrait le plan. */
export function estUnTelephone(ecran = window.screen) {
    const petitCote = Math.min(ecran?.width || 0, ecran?.height || 0);
    const tactile = Boolean(window.matchMedia?.("(pointer: coarse)").matches);
    return petitCote > 0 && petitCote < PETIT_COTE_TELEPHONE && tactile;
}

/** Vrai si la page est déjà en plein écran : par la caisse elle-même, ou
 * parce que la fenêtre l'est déjà (application installée en plein écran,
 * navigateur en plein écran). */
export function estEnPleinEcran(doc = document) {
    return Boolean(
        doc.fullscreenElement ||
            doc.webkitFullscreenElement ||
            window.matchMedia?.("(display-mode: fullscreen)").matches
    );
}

/** Demande le plein écran pour toute la page, si l'appareil le permet et
 * qu'elle n'y est pas déjà. À appeler pendant un geste de l'utilisateur
 * (Chrome refuse sinon). Un refus ne dit rien : la caisse marche aussi avec
 * les barres. Rend vrai si une demande est partie. */
export function demanderPleinEcran(doc = document) {
    if (estEnPleinEcran(doc)) {
        return false;
    }
    const racine = doc.documentElement;
    const demande = racine.requestFullscreen || racine.webkitRequestFullscreen;
    const permis = doc.fullscreenEnabled ?? doc.webkitFullscreenEnabled ?? true;
    if (!demande || !permis) {
        return false;
    }
    try {
        const promesse = demande.call(racine, { navigationUI: "hide" });
        promesse?.catch?.(() => {});
    } catch {
        return false;
    }
    return true;
}
