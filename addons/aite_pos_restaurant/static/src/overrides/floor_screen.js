/** Le plan verrouillé (spécification, partie 1.1 A ; T17).
 *
 * - une phrase d'état sous la barre ; caisse pas encore ouverte : un bandeau
 *   et le bouton « Ouvrir la caisse » (la fenêtre du code s'ouvre d'elle-même
 *   au montage du plan : Odoo appelle `openOpeningControl`) ;
 * - les tables ne se glissent plus : le glisser d'Odoo délie et lie les
 *   tables hors mode d'édition, et le compte de la caisse n'écrit pas les
 *   tables. Un écouteur `pointerdown` en phase de capture, posé sur le plan,
 *   arrête la propagation vers celui d'Odoo ; le `click` passe (il ouvre la
 *   table).
 *
 * Incrément 5 — le plan en couleurs (REST-17) : gris = libre, vert =
 * ouverte, orange = ouverte depuis le délai de la caisse ou plus ; la durée
 * sous le numéro (« 35 min », « 1 h 05 »), comptée depuis l'heure
 * d'ouverture posée par le serveur ; une légende en bas. Une minuterie de
 * 30 secondes appelle `pos.aiteTic()`, qui fait recalculer couleurs et
 * durées sans que personne ne touche l'écran ; l'heure est lue par
 * `luxon.DateTime.now()`.
 *
 * Plusieurs groupes sur une même table : la table reste occupée tant qu'un
 * groupe est ouvert (« 12 » payée, « 12B » pas encore) ; sa couleur et sa
 * durée sont celles du groupe ouvert le plus ancien ; une pastille « ×2 »
 * (« ×3 », « ×4 ») dit combien de groupes elle porte ; la pastille rouge
 * d'Odoo (pas encore envoyé) compte aussi les produits des groupes.
 *
 * Une couleur par envoi (demande du Messager du 19/12/2026 ; réglage de la
 * caisse, décoché d'office ; utils/couleurs.js) : une table occupée porte
 * `data-aite-envoi`, 0 (ouverte, rien d'envoyé : blanche, contour en tirets)
 * ou 1 à 6 (la couleur de son dernier envoi, numéroté par le serveur) ; la
 * feuille de style pose cette couleur à la place du vert et de l'orange. Le
 * délai reste dit par `data-aite-alerte` (« orange ») : un cadre noir et
 * blanc dans la table et la durée en blanc sur noir. Une table libre garde le
 * gris ; une table liée à une autre prend la couleur de sa table parente.
 *
 * Le plan à l'échelle de l'écran (18.0.1.0.19, tablette du Messager : 960 ×
 * 600 points en plein écran, un plan dessiné de 1 016 × 621) : Odoo affiche
 * le plan à sa taille, quitte à le faire défiler, et le remplaçait par la
 * liste sur cette tablette. En mode, le plan (tables et image des noms des
 * blocs) est mis à l'échelle de la place laissée par la barre, la phrase et
 * la légende : échelle = min(largeur / largeur du plan, hauteur / hauteur
 * du plan), une fois et demie au plus ; calé en haut, centré en largeur,
 * sans défilement. Les tables et l'image sont réduites ensemble (une seule
 * transformation, sur la boîte des tables, qui porte aussi l'image) : elles
 * restent accordées à toute échelle. L'échelle est refaite quand la place
 * change (rotation, plein écran, fenêtre), sans recharger.
 *
 * Plusieurs salles (18.0.1.0.20 : « Salle » et « À emporter » au Messager) :
 * l'échelle est celle de la salle affichée (ses tables et son image, ou
 * aucune image), refaite dès le toucher sur l'onglet (`selectFloor`), avant
 * que la caisse redessine le plan : il passe d'une salle à l'autre sans
 * disparaître un instant. Tant que celle de la nouvelle salle ne peut pas
 * être calculée (taille de son image pas encore lue), le plan reste masqué :
 * jamais une salle à l'échelle de la précédente. La phrase d'état est
 * écrite dans la rangée des onglets des salles, plus basse que celle
 * d'Odoo (floor_screen.xml, restaurant.scss) : le plan garde la place qu'il
 * a avec une seule salle.
 *
 * Le dessin portrait (demande du Messager : tablette tenue en portrait,
 * « trop d'espace vide et les tables sont trop petites ») : quand la place
 * du plan est plus haute que large et que la salle a un dessin portrait
 * utilisable (utils/plan_portrait.js : chaque table a sa place portrait, est
 * encore à sa place paysage de référence, n'est réunie à aucune autre, et
 * aucune ne se chevauche), les tables sont dessinées à leur place portrait,
 * sur l'image de fond portrait de la salle, dans le cadre portrait de la
 * salle ; l'échelle se calcule de la même façon. Sinon, rien ne change : le
 * dessin paysage, mis à l'échelle. Le choix est refait avec l'échelle
 * (rotation, plein écran, changement de salle, table ajoutée ou déplacée
 * ailleurs), sans recharger ; tant que le dessin affiché n'est pas celui
 * qu'il faut, le plan reste masqué (jamais des tables à la place portrait
 * avec l'échelle du paysage, ni l'inverse). Une salle qui a un dessin
 * portrait (cadre posé) mais s'affiche en largeur sur un écran plus haut que
 * large dit pourquoi, sous le plan (`aitePhrasePaysage` : la table ajoutée
 * ou déplacée qui en est la cause). En mode « Modifier le plan », comme
 * avant : le dessin paysage d'Odoo, à sa taille (c'est lui qu'on modifie). */
import { patch } from "@web/core/utils/patch";
import { onMounted, onWillUnmount, useEffect, useExternalListener, useState } from "@odoo/owl";
import { FloorScreen } from "@pos_restaurant/app/floor_screen/floor_screen";
import { getOrderChanges } from "@point_of_sale/app/models/utils/order_change";
import { TEXTES } from "@aite_pos_restaurant/utils/messages";
import { pastilleDesGroupes } from "@aite_pos_restaurant/utils/groupes";
import { TIC } from "@aite_pos_restaurant/utils/alerte";
import { couleurEnvoi, numeroDeLaTable } from "@aite_pos_restaurant/utils/couleurs";
import { ECHELLE_MAX, ECHELLE_SANS_DUREE, HAUTEUR_DUREE } from "@aite_pos_restaurant/utils/ecran";
import {
    causePaysage,
    phrasePaysage,
    placesPortrait,
    zoneEnPortrait,
} from "@aite_pos_restaurant/utils/plan_portrait";

/** Taille naturelle des images de salle, par adresse, gardée pour toute la
 * vie de la caisse : au retour sur le plan (après chaque commande), l'échelle
 * se calcule sans attendre l'image. Valeur : `{pret, largeur, hauteur,
 * attente}` (`attente` : les plans à refaire quand l'image arrive). */
const TAILLES_DES_IMAGES = new Map();

/** Une image de salle ne compte dans la taille du dessin que si elle ne
 * dépasse pas l'étendue des tables de plus d'un quart : une photo ou un scan
 * bien plus grand que la salle dessinée ne fait pas rapetisser les tables ;
 * elle est alors coupée au cadre des tables. */
const IMAGE_DEPASSEMENT_MAX = 1.25;

patch(FloorScreen.prototype, {
    setup() {
        super.setup(...arguments);
        this.aiteTextes = TEXTES;
        const sansGlisser = (ev) => {
            if (this.pos.aiteActif && !this.pos.isEditMode && ev.target.closest?.(".table")) {
                ev.stopPropagation();
            }
        };
        let plan = null;
        let minuterie = null;
        // Le plan à l'échelle : `ajuste` dit si l'échelle est appliquée.
        // `salle` : la salle pour laquelle l'échelle a été calculée.
        // `portrait` : le dessin portrait est affiché ; `zonePortrait` : la
        // place du plan, à la dernière mesure, est plus haute que large.
        this.aitePlan = useState({
            ajuste: false,
            echelle: 1,
            largeur: 0,
            hauteur: 0,
            salle: null,
            portrait: false,
            zonePortrait: false,
        });
        let observateur = null;
        // Rotation, entrée et sortie du plein écran, fenêtre agrandie : le
        // choix plan ou liste (l'écran a pu changer : fenêtre portée sur un
        // autre écran), l'échelle du plan et la largeur de la liste sont
        // refaits.
        useExternalListener(window, "resize", () => this.aiteTailleChangee());
        // Entrée et sortie du mode édition : le plan quitte ou retrouve
        // l'échelle (Odoo ne recalcule la taille du plan qu'au changement de
        // salle ou de style).
        useEffect(
            () => {
                if (this.pos.aiteActif) {
                    this.computeFloorSize();
                }
            },
            () => [this.pos.isEditMode]
        );
        // Une table de la salle affichée change de place ou de taille, est
        // ajoutée ou retirée (autre poste, « Modifier le plan ») : le dessin
        // portrait peut devenir possible ou ne plus l'être ; le choix et
        // l'échelle sont refaits (le plan est masqué entre-temps :
        // aitePlanEnAttente).
        useEffect(
            () => {
                if (this.aitePlanAjustable) {
                    this.aiteAjusterPlan();
                }
            },
            () => [this.aitePlanAjustable && this.aitePortraitVoulu]
        );
        onMounted(() => {
            plan = this.floorMapRef.el;
            plan?.addEventListener("pointerdown", sansGlisser, true);
            if (this.pos.aiteActif) {
                minuterie = setInterval(() => this.pos.aiteTic(), TIC);
                // Retour sur le plan : le choix est refait.
                this.pos.aiteChoisirStylePlan();
                // La place du plan change aussi sans que la fenêtre change
                // (légende sur deux lignes, bandeau « caisse fermée ») :
                // l'échelle suit la boîte du plan elle-même.
                const zone = this.floorScrollBox.el;
                if (zone && window.ResizeObserver) {
                    observateur = new ResizeObserver(() => this.aiteAjusterPlan());
                    observateur.observe(zone);
                }
            }
        });
        onWillUnmount(() => {
            plan?.removeEventListener("pointerdown", sansGlisser, true);
            clearInterval(minuterie);
            observateur?.disconnect();
        });
    },

    // ------------------------------------------------------------------
    // Le plan à l'échelle de l'écran (18.0.1.0.19)
    // ------------------------------------------------------------------

    /** Le plan dessiné de la caisse en mode, hors édition, avec des tables :
     * il est mis à l'échelle. La liste (téléphone) et une salle vide gardent
     * l'affichage d'Odoo. */
    get aitePlanAjustable() {
        return Boolean(
            this.pos.aiteActif &&
                !this.pos.isEditMode &&
                this.pos.floorPlanStyle !== "kanban" &&
                this.activeFloor &&
                this.activeTables?.length
        );
    },

    /** Odoo donne au plan la taille du dessin, au moins celle de la place
     * (il défile si le dessin est plus grand). En mode, le plan prend la
     * taille du dessin mis à l'échelle (`aiteAjusterPlan`). Appelé par Odoo
     * au montage et au changement de salle ou de style, et par le correctif
     * quand la taille de la fenêtre change et à l'entrée ou à la sortie du
     * mode édition. */
    computeFloorSize() {
        if (!this.aitePlanAjustable) {
            if (this.aitePlan.ajuste) {
                this.aitePlan.ajuste = false;
            }
            return super.computeFloorSize(...arguments);
        }
        this.aiteAjusterPlan();
    },

    /** La fenêtre a changé de taille (rotation, plein écran). Plan : l'échelle
     * est refaite. Liste (téléphone) : Odoo lui donne la largeur de la
     * fenêtre au chargement seulement ; elle reprend celle de la fenêtre
     * tournée. */
    aiteTailleChangee() {
        if (!this.pos.aiteActif) {
            return;
        }
        this.pos.aiteChoisirStylePlan();
        this.computeFloorSize();
    },

    /** Taille naturelle de l'image de salle (`null` tant qu'elle n'est pas
     * lue ; le plan est refait quand elle arrive). Lue une fois par adresse,
     * pour toute la vie de la caisse. */
    aiteTailleDeLImage(adresse = this.floorBackround) {
        let taille = TAILLES_DES_IMAGES.get(adresse);
        if (!taille) {
            taille = { pret: false, largeur: 0, hauteur: 0, attente: new Set() };
            TAILLES_DES_IMAGES.set(adresse, taille);
            const img = new Image();
            img.onload = img.onerror = () => {
                taille.largeur = img.naturalWidth || 0;
                taille.hauteur = img.naturalHeight || 0;
                taille.pret = true;
                for (const refaire of taille.attente) {
                    refaire();
                }
                taille.attente.clear();
            };
            img.src = adresse;
        }
        if (!taille.pret) {
            taille.attente.add(() => this.aiteAjusterPlan());
            return null;
        }
        return taille;
    },

    /** La taille du dessin, en pixels du plan : le coin bas-droit de la table
     * la plus à droite et de la plus basse ; l'image de salle l'agrandit si
     * elle déborde un peu (au plus d'un quart : IMAGE_DEPASSEMENT_MAX). `null`
     * tant que la taille de l'image n'est pas connue. */
    aiteTailleDuDessin() {
        const tables = this.activeTables || [];
        let largeur = Math.max(0, ...tables.map((table) => table.getX() + table.width));
        let hauteur = Math.max(0, ...tables.map((table) => table.getY() + table.height));
        if (this.activeFloor.floor_background_image) {
            const image = this.aiteTailleDeLImage();
            if (!image) {
                return null;
            }
            if (image.largeur <= largeur * IMAGE_DEPASSEMENT_MAX) {
                largeur = Math.max(largeur, image.largeur);
            }
            if (image.hauteur <= hauteur * IMAGE_DEPASSEMENT_MAX) {
                hauteur = Math.max(hauteur, image.hauteur);
            }
        }
        return largeur > 0 && hauteur > 0 ? { largeur, hauteur } : null;
    },

    /** La taille du dessin portrait (`places` : placesPortrait), en pixels du
     * dessin : le cadre portrait de la salle, agrandi au besoin jusqu'au coin
     * bas-droit des tables ; l'image portrait l'agrandit si elle déborde un
     * peu (au plus d'un quart), comme en paysage. `null` tant que la taille
     * de l'image n'est pas connue. */
    aiteTailleDuDessinPortrait(places) {
        const salle = this.activeFloor;
        const tables = [...places.values()];
        let largeur = Math.max(salle.aite_portrait_largeur || 0, ...tables.map((p) => p.x + p.largeur));
        let hauteur = Math.max(salle.aite_portrait_hauteur || 0, ...tables.map((p) => p.y + p.hauteur));
        if (salle.aite_portrait_fond) {
            const image = this.aiteTailleDeLImage(this.aiteFondPortrait);
            if (!image) {
                return null;
            }
            if (image.largeur <= largeur * IMAGE_DEPASSEMENT_MAX) {
                largeur = Math.max(largeur, image.largeur);
            }
            if (image.hauteur <= hauteur * IMAGE_DEPASSEMENT_MAX) {
                hauteur = Math.max(hauteur, image.hauteur);
            }
        }
        return largeur > 0 && hauteur > 0 ? { largeur, hauteur } : null;
    },

    /** Les places portrait des tables de la salle affichée (Map), ou `null`
     * si elle n'a pas de dessin portrait utilisable (utils/plan_portrait.js). */
    get aitePlacesDeLaSalle() {
        return this.activeFloor ? placesPortrait(this.activeTables) : null;
    },

    /** Le dessin portrait est celui qu'il faut : place du plan plus haute que
     * large (dernière mesure), salle au dessin portrait utilisable. */
    get aitePortraitVoulu() {
        return Boolean(this.aitePlan.zonePortrait && this.aitePlacesDeLaSalle);
    },

    /** Les places portrait à dessiner (Map table → place), ou `null` : le
     * dessin paysage. Lu une fois par rendu (floor_screen.xml). */
    get aitePlacesAffichees() {
        if (!this.aitePlan.ajuste || !this.aitePlan.portrait || this.aitePlan.salle !== this.activeFloor?.id) {
            return null;
        }
        return this.aitePlacesDeLaSalle;
    },

    /** La place d'une table à l'écran, en pixels du dessin affiché : sa place
     * portrait, ou celle d'Odoo (paysage). */
    aiteGeo(table, places) {
        const place = places?.get(table);
        if (place) {
            return { x: place.x, y: place.y, l: place.largeur, h: place.hauteur };
        }
        return { x: table.getX(), y: table.getY(), l: table.width, h: table.height };
    },

    /** Table basse et large (18.0.1.0.17) : numéro, durée et pastille sur une
     * ligne. Lue sur le dessin affiché. */
    aiteBasse(table, places) {
        const { l, h } = this.aiteGeo(table, places);
        return h < 56 && l >= 120;
    },

    /** Sous le plan, quand la salle a un dessin portrait (son cadre est
     * posé) mais reste en paysage alors que la place est plus haute que
     * large : la table (ou les deux tables qui se recouvrent) qui en est la
     * cause, pour que le responsable la corrige. Vide sinon. */
    get aitePhrasePaysage() {
        const salle = this.activeFloor;
        if (
            !this.aitePlan.ajuste ||
            this.aitePlan.portrait ||
            !this.aitePlan.zonePortrait ||
            !salle ||
            this.aitePlan.salle !== salle.id ||
            !(salle.aite_portrait_largeur > 0 && salle.aite_portrait_hauteur > 0)
        ) {
            return "";
        }
        return phrasePaysage(causePaysage(this.activeTables));
    },

    get aiteFondPortrait() {
        return this.activeFloor?.aite_portrait_fond
            ? "data:image/png;base64," + this.activeFloor.aite_portrait_fond
            : null;
    },

    /** L'image dessinée sous les tables : celle du dessin affiché (en
     * portrait, l'image portrait, ou aucune). */
    get aiteFondAffiche() {
        if (this.aitePlan.portrait) {
            return this.aiteFondPortrait;
        }
        return this.activeFloor?.floor_background_image ? this.floorBackround : null;
    },

    /** Met le plan à l'échelle de sa boîte. La boîte du plan (`.floor-map`)
     * prend la taille du dessin réduit (ou agrandi) : elle ne dépasse pas, et
     * Odoo n'a rien à faire défiler. Les tables et l'image sont dessinées à
     * leur taille dans la boîte des tables, réduite d'un bloc
     * (floor_screen.xml). Plan qui n'est plus ajustable (liste, édition) :
     * l'échelle est retirée et Odoo reprend la main. */
    aiteAjusterPlan() {
        if (!this.aitePlanAjustable) {
            if (this.aitePlan.ajuste && this.floorMapRef.el) {
                this.computeFloorSize();
            }
            return;
        }
        const zone = this.floorScrollBox.el;
        if (!zone) {
            return;
        }
        // Le dessin : portrait si la place est plus haute que large et que la
        // salle en a un utilisable ; sinon paysage.
        const zonePortrait = zoneEnPortrait(zone.clientWidth, zone.clientHeight);
        const places = zonePortrait ? placesPortrait(this.activeTables) : null;
        const dessin = places ? this.aiteTailleDuDessinPortrait(places) : this.aiteTailleDuDessin();
        if (this.aitePlan.zonePortrait !== zonePortrait) {
            this.aitePlan.zonePortrait = zonePortrait;
        }
        if (!dessin) {
            // Autre salle, dont l'image n'est pas encore lue : le plan est
            // masqué en attendant (il n'est jamais montré à l'échelle de la
            // salle d'avant) ; il revient quand l'image arrive.
            if (this.aitePlan.ajuste && this.aitePlan.salle !== this.activeFloor.id) {
                this.aitePlan.ajuste = false;
            }
            return;
        }
        const echelle = Math.min(
            zone.clientWidth / dessin.largeur,
            zone.clientHeight / dessin.hauteur,
            ECHELLE_MAX
        );
        if (!(echelle > 0)) {
            return; // boîte pas encore affichée
        }
        Object.assign(this.aitePlan, {
            ajuste: true,
            echelle,
            largeur: dessin.largeur,
            hauteur: dessin.hauteur,
            salle: this.activeFloor.id,
            portrait: Boolean(places),
        });
        this.state.floorWidth = `${Math.floor(dessin.largeur * echelle)}px`;
        this.state.floorHeight = `${Math.floor(dessin.hauteur * echelle)}px`;
    },

    /** Changement de salle (onglet) : l'échelle de la nouvelle salle est
     * calculée tout de suite, avant que la caisse redessine le plan — sinon
     * il serait masqué le temps d'une image (aitePlanEnAttente), un
     * clignotement visible sur une tablette lente. Elle l'est toujours quand
     * la salle n'a pas d'image, ou que son image est déjà lue (une fois par
     * adresse, pour toute la vie de la caisse). Odoo la refait après le
     * rendu (`computeFloorSize`) : même résultat. */
    selectFloor(floor) {
        super.selectFloor(...arguments);
        if (this.pos.aiteActif) {
            this.aiteAjusterPlan();
        }
    },

    /** Le plan attend son échelle (taille de l'image pas encore lue, boîte pas
     * encore mesurée, ou salle qui vient de changer : l'échelle calculée est
     * celle d'une autre salle) : il reste masqué, au lieu d'apparaître un
     * instant à sa taille réelle, ou à l'échelle de l'autre salle, puis de
     * changer. */
    get aitePlanEnAttente() {
        return (
            this.aitePlanAjustable &&
            (!this.aitePlan.ajuste ||
                this.aitePlan.salle !== this.activeFloor.id ||
                this.aitePlan.portrait !== this.aitePortraitVoulu)
        );
    },

    /** Plusieurs salles sur la caisse, plan verrouillé (hors édition), caisse
     * ouverte : la phrase d'état est écrite dans la rangée des onglets des
     * salles (18.0.1.0.20). */
    get aitePhraseAvecLesSalles() {
        return Boolean(
            this.pos.aiteActif &&
                !this.pos.isEditMode &&
                !this.aiteCaisseFermee &&
                this.pos.config.floor_ids?.length > 1
        );
    },

    /** Sous l'échelle ECHELLE_SANS_DUREE, la durée n'est plus écrite dans
     * la table (attribut `data-aite-sans-duree`), sauf dans une table haute
     * (pas une table basse et large, où elle irait à côté du numéro) qui
     * garde à l'écran au moins HAUTEUR_DUREE points de haut : la durée y
     * tient sous le numéro (18.0.1.0.20 : les tables de la salle « À
     * emporter » du Messager, 148 × 105, font encore 65 × 46 points sur la
     * tablette avec ses barres, à l'échelle 0,44). */
    aiteSansDuree(table, places) {
        if (!this.aitePlan.ajuste || this.aitePlan.echelle >= ECHELLE_SANS_DUREE) {
            return false;
        }
        const { l, h } = this.aiteGeo(table, places);
        const basse = h < 56 && l >= 120;
        return basse || h * this.aitePlan.echelle < HAUTEUR_DUREE;
    },

    /** La réduction de la boîte des tables. La boîte a la taille du dessin
     * (pas celle de la boîte du plan, qui a déjà la taille mise à l'échelle :
     * agrandie, elle déborderait). `--aite-echelle` : la feuille de style
     * divise par l'échelle la taille des petits textes des tables (durée,
     * « ×2 », pastille rouge, numéro), pour qu'ils gardent une taille lisible
     * à l'écran. */
    get aiteStyleTables() {
        const { echelle, largeur, hauteur } = this.aitePlan;
        return (
            `width: ${largeur}px !important; height: ${hauteur}px !important; ` +
            `transform: scale(${echelle}); transform-origin: 0 0; --aite-echelle: ${echelle};`
        );
    },

    /** Le cadre de l'image de salle : la taille du dessin ; une image plus
     * grande y est coupée. */
    get aiteStyleFond() {
        return `width: ${this.aitePlan.largeur}px; height: ${this.aitePlan.hauteur}px;`;
    },

    get aiteCaisseFermee() {
        return this.pos.aiteActif && this.pos.session.state === "opening_control";
    },
    aiteOuvrirLaCaisse() {
        this.pos.openOpeningControl();
    },

    // ------------------------------------------------------------------
    // Incrément 5 : couleurs, durée, légende
    // ------------------------------------------------------------------

    /** Minutes depuis l'ouverture de la table (son addition ouverte ou celle
     * de sa table parente ; avec plusieurs groupes, le plus ancien), ou
     * `null` pour une table libre ou une addition pas encore enregistrée.
     * Lire `pos.aiteHorloge` abonne le plan au tic de la minuterie. */
    aiteMinutes(table) {
        void this.pos.aiteHorloge; // abonnement au tic de la minuterie
        return this.pos.aiteMinutesDeLaTable(table);
    },

    /** « libre », « vert » ou « orange » (attribut `data-aite-alerte`). Une
     * table occupée dont l'addition n'a pas encore d'heure (pas encore
     * enregistrée) est verte. */
    aiteAlerte(table) {
        if (!this.pos.aiteTableOccupee(table)) {
            return "libre";
        }
        return this.pos.aiteAlerte(this.aiteMinutes(table) ?? 0);
    },

    /** Une couleur par envoi : la couleur de la table (attribut
     * `data-aite-envoi`), « 0 » à « 6 » pour une table occupée, rien pour
     * une table libre ou quand la caisse n'a pas le réglage. */
    aiteEnvoi(table) {
        if (!this.pos.aiteCouleurParEnvoi) {
            return undefined;
        }
        // Les additions de la table, lues une fois : occupée (la règle de
        // `aiteTableOccupee`) et numéro du dernier envoi.
        const groupes = this.pos.aiteGroupesDeLaTable(table);
        if (!this.pos.tableHasOrders(table) && !groupes.some((o) => !o.table_id)) {
            return undefined;
        }
        return String(couleurEnvoi(numeroDeLaTable(groupes.map((o) => o.aite_numero_envoi))));
    },

    /** La durée sous le numéro : « 35 min », « 1 h 05 » ; rien pour une
     * table libre. */
    aiteDuree(table) {
        if (!this.pos.aiteTableOccupee(table)) {
            return "";
        }
        const minutes = this.aiteMinutes(table);
        return minutes === null ? "" : TEXTES.duree(minutes);
    },

    /** La pastille des groupes : « ×2 », « ×3 », « ×4 » ; rien pour une
     * table à un seul groupe, ni pour une table liée à une autre (la table
     * parente la porte). */
    aiteGroupes(table) {
        if (table.parent_id) {
            return "";
        }
        return pastilleDesGroupes(this.pos.aiteGroupesDeLaTable(table).length);
    },

    /** La pastille rouge d'Odoo (produits pas encore envoyés) ne compte que
     * les additions qui portent la table : en mode, le même calcul s'ajoute
     * pour les groupes sans table (« 12B ») de cette table. */
    getChangeCount(table) {
        const data = super.getChangeCount(...arguments);
        if (!this.pos.aiteActif || !data || table.parent_id) {
            return data;
        }
        for (const order of this.pos.aiteGroupesDeLaTable(table)) {
            if (order.table_id || !order.last_order_preparation_change?.lines) {
                continue; // déjà comptée par Odoo, ou sans état d'envoi lisible
            }
            const changes = getOrderChanges(order, false, this.pos.orderPreparationCategories);
            data.changes += changes.nbrOfChanges;
            data.skip += changes.nbrOfSkipped;
        }
        return data;
    },

    get aiteLegende() {
        return TEXTES.legendeParties(
            this.pos.config.aite_delai_alerte,
            Boolean(this.pos.config.aite_groupes_table),
            this.pos.aiteCouleurParEnvoi
        );
    },
});
