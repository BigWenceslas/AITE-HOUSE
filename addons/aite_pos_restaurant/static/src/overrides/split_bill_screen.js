/** Diviser l'addition (spécification, partie 4.1 ; Q29, F20 ; incrément 3).
 *
 * - toute l'addition sélectionnée : rien à diviser (R30) ;
 * - ce qui a été saisi sur l'addition est d'abord enregistré (journal des
 *   saisies), et une synchronisation en cours de l'origine est attendue
 *   (Odoo l'écarterait, et la part et l'origine seraient enregistrées
 *   ensemble avec les mêmes produits) ; la division est ensuite signalée au
 *   serveur comme un déplacement : ni saisie, ni retrait ;
 * - la part (« 12B ») reçoit l'origine, le groupe (la première addition
 *   divisée), l'heure d'ouverture, « ouverte par » et le numéro d'envoi
 *   (une couleur par envoi) de l'addition divisée, et 0 personne : les personnes restent sur
 *   l'origine (Odoo lui en retire une) ;
 * - le nom de la part suit la même règle que le nom d'un groupe
 *   (`nomDuGroupeSuivant`) : le nom de l'addition divisée et la lettre qui
 *   suit la plus grande lettre déjà ouverte, sinon « B ». La règle d'Odoo
 *   prend pour une suite de « 1 » tout nom dont « tout sauf le dernier
 *   caractère » vaut « 1 » : avec la table 13 ouverte, la part de la table 1
 *   s'appelait « 14 ». Mêmes noms qu'avant dans les autres cas (« 12B »,
 *   « 12C », « 12BB »). Après « Z », la règle d'Odoo reprend la main (son
 *   refus au-delà de 26 parts). */
import { patch } from "@web/core/utils/patch";
import { SplitBillScreen } from "@pos_restaurant/app/split_bill_screen/split_bill_screen";
import { MESSAGES, TEXTES } from "@aite_pos_restaurant/utils/messages";
import { nomDuGroupeSuivant } from "@aite_pos_restaurant/utils/groupes";

patch(SplitBillScreen.prototype, {
    setup() {
        super.setup(...arguments);
        this.aiteTextes = TEXTES; // « Créer l'addition à part » (gabarit)
    },
    async createSplittedOrder() {
        if (!this.pos.aiteActif) {
            return super.createSplittedOrder(...arguments);
        }
        const origine = this.currentOrder;
        const lignes = origine.lines;
        if (lignes.length && lignes.every((line) => this.qtyTracker[line.uuid] === line.get_quantity())) {
            this.pos.notification.add(MESSAGES.R30, { type: "danger" });
            return;
        }
        await this.pos.aiteQuitterAddition(origine);
        await this.pos.aiteAttendreSynchro(origine);
        this.pos.aiteDeplacementEnCours = true;
        try {
            return await super.createSplittedOrder(...arguments);
        } finally {
            this.pos.aiteDeplacementEnCours = false;
        }
    },
    _getSplitOrderName(originalOrderName) {
        if (!this.pos.aiteActif) {
            return super._getSplitOrderName(...arguments);
        }
        const nomsOuverts = this.pos.get_open_orders().map((order) => this._getOrderName(order));
        return (
            nomDuGroupeSuivant(originalOrderName, nomsOuverts) ??
            super._getSplitOrderName(...arguments)
        );
    },
    async preSplitOrder(originalOrder, newOrder) {
        await super.preSplitOrder(...arguments);
        if (this.pos.aiteActif) {
            newOrder.update({
                aite_origine_uuid: originalOrder.uuid,
                // La clé du groupe (« Addition » sur une table divisée) : la
                // première addition divisée, pour les parts de parts aussi.
                aite_groupe_uuid: originalOrder.aite_groupe_uuid || originalOrder.uuid,
                aite_heure_ouverture: originalOrder.aite_heure_ouverture || false,
                aite_ouverte_par_id: originalOrder.aite_ouverte_par_id || this.pos.cashier,
                // Une couleur par envoi : ses produits sont partis avec
                // l'addition divisée (accepté par le serveur pendant la
                // division seulement).
                aite_numero_envoi: originalOrder.aite_numero_envoi || 0,
            });
            newOrder.setCustomerCount(0);
        }
    },
    async postSplitOrder(originalOrder, newOrder) {
        await super.postSplitOrder(...arguments);
        if (this.pos.aiteActif) {
            // Odoo retire une personne à l'origine après l'enregistrement : elle
            // garde les siennes, comme sur le serveur.
            originalOrder.customer_count += 1;
        }
    },
});
