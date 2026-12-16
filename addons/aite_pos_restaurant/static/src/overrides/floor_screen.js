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
 * d'Odoo (pas encore envoyé) compte aussi les produits des groupes. */
import { patch } from "@web/core/utils/patch";
import { onMounted, onWillUnmount } from "@odoo/owl";
import { FloorScreen } from "@pos_restaurant/app/floor_screen/floor_screen";
import { getOrderChanges } from "@point_of_sale/app/models/utils/order_change";
import { TEXTES } from "@aite_pos_restaurant/utils/messages";
import { pastilleDesGroupes } from "@aite_pos_restaurant/utils/groupes";
import { TIC } from "@aite_pos_restaurant/utils/alerte";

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
        onMounted(() => {
            plan = this.floorMapRef.el;
            plan?.addEventListener("pointerdown", sansGlisser, true);
            if (this.pos.aiteActif) {
                minuterie = setInterval(() => this.pos.aiteTic(), TIC);
            }
        });
        onWillUnmount(() => {
            plan?.removeEventListener("pointerdown", sansGlisser, true);
            clearInterval(minuterie);
        });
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
            Boolean(this.pos.config.aite_groupes_table)
        );
    },
});
