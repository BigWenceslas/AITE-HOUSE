/** Boutons de l'écran de commande (spécification, partie 4.1).
 *
 * - « Déplacer ou réunir » abandonné (toucher le plan hors d'une table) :
 *   Odoo reste sur le plan sans changer d'écran, au nom de la personne
 *   identifiée ; un second écouteur, à usage unique, verrouille alors le plan.
 *   Le même écouteur fait retomber le drapeau d'un déplacement abandonné par
 *   les 5 minutes sans activité quand le premier toucher qui suit n'est pas
 *   une table (l'écouteur d'Odoo ne rappelle alors pas transferOrder) ; un
 *   nouveau déplacement le fait retomber aussi ;
 * - « Remboursement » : réservé au manager (R16) ; avec une identification
 *   gardée, le code est redemandé (`aiteConfirmerResponsable`) ;
 * - incrément 3 : « {p} personnes » ouvre l'étape personnes de notre fenêtre
 *   (huit gros boutons, pas de zéro) au lieu de la fenêtre numérique d'Odoo
 *   (« Des convives ? », touche 0, virgule, « Discard ») ; après une
 *   « Addition » imprimée, le poste revient au plan verrouillé ;
 * - « Addition » sur une table divisée (constat du client, table 7B) : toutes
 *   les additions encore ouvertes du groupe (l'origine et ses parts,
 *   `aiteAdditionsDuGroupe`) partent à l'imprimante, un ticket par addition,
 *   dans l'ordre de création ; sans imprimante, une seule fenêtre les montre
 *   empilées (`AiteAdditionsPopup`). Sans division, une seule addition : le
 *   comportement d'avant (l'aperçu d'Odoo sans imprimante) ;
 * - plusieurs groupes sur une table : « Nouveau groupe à cette table » ferme
 *   « Actions » puis ouvre le groupe (`pos.aiteNouveauGroupe`) ; « Addition »
 *   sur un groupe (« 12B ») n'imprime que ce groupe, puis le poste revient au
 *   plan, comme pour une table : on retrouve le groupe en touchant sa table. */
import { patch } from "@web/core/utils/patch";
import { ControlButtons } from "@point_of_sale/app/screens/product_screen/control_buttons/control_buttons";
import { OrderReceipt } from "@point_of_sale/app/screens/receipt_screen/receipt/order_receipt";
import "@pos_restaurant/app/control_buttons/control_buttons";
import { BillScreen } from "@pos_restaurant/app/bill_screen/bill_screen";
import { MESSAGES, TEXTES, TITRES } from "@aite_pos_restaurant/utils/messages";
import { AiteAdditionsPopup } from "@aite_pos_restaurant/components/additions_popup/additions_popup";

patch(ControlButtons.prototype, {
    setup() {
        super.setup(...arguments);
        this.aiteTextes = TEXTES;
    },
    clickTransferOrder() {
        if (this.pos.aiteActif) {
            this.pos.aiteTransfertAbandonne = false; // un nouveau déplacement
        }
        const resultat = super.clickTransferOrder(...arguments);
        if (this.pos.aiteActif) {
            const pos = this.pos;
            const surveiller = (ev) => {
                if (ev.target.closest(".button-floor")) {
                    return; // changer de salle : le déplacement continue
                }
                document.removeEventListener("click", surveiller);
                if (!ev.target.closest(".table")) {
                    // Odoo a retiré son écouteur sans appeler transferOrder.
                    pos.aiteTransfertAbandonne = false;
                    pos.aiteVerrouillerSurPlan();
                }
            };
            document.addEventListener("click", surveiller);
        }
        return resultat;
    },
    async clickRefund() {
        if (this.pos.aiteActif) {
            const permis = await this.pos.aiteConfirmerResponsable("rembourser", TITRES.rembourser);
            if (!permis) {
                if (permis === false) {
                    this.pos.notification.add(MESSAGES.R16, { type: "danger" });
                }
                return;
            }
        }
        return super.clickRefund(...arguments);
    },
    aiteNouveauGroupe() {
        this.dialog.closeAll(); // « Actions »
        return this.pos.aiteNouveauGroupe();
    },
    async clickTableGuests() {
        if (!this.pos.aiteActif) {
            return super.clickTableGuests(...arguments);
        }
        const order = this.currentOrder;
        if (!order) {
            return;
        }
        this.dialog.closeAll(); // depuis « Actions » sur petit écran
        const personnes = await this.pos.aiteDemanderPersonnes(
            TITRES.personnes(this.pos.aiteNomAddition(order))
        );
        if (personnes) {
            order.setCustomerCount(personnes);
            this.pos.addPendingOrder([order.id]);
        }
    },
    async clickPrintBill() {
        if (!this.pos.aiteActif) {
            return super.clickPrintBill(...arguments);
        }
        const order = this.pos.get_order();
        const additions = this.pos.aiteAdditionsDuGroupe(order);
        let imprime = false;
        let rang = 0;
        for (; rang < additions.length; rang++) {
            if (rang) {
                await this.pos.aiteAttendreRendu();
            }
            imprime = await this.printer.print(OrderReceipt, {
                data: this.pos.orderExportForPrinting(additions[rang]),
                formatCurrency: this.env.utils.formatCurrency,
            });
            if (!imprime) {
                break; // pas d'imprimante (ou panne) : l'aperçu, ci-dessous
            }
        }
        if (imprime) {
            this.dialog.closeAll();
            // L'addition d'une table est partie à l'imprimante : retour au plan
            // verrouillé. Une part divisée (« 4B ») n'a pas de table : sur le
            // plan, on ne la retrouverait pas ; la caisse reste sur elle, pour
            // l'encaisser (constat du client). Un groupe (« 4B ») se retrouve
            // en touchant sa table : retour au plan, comme pour une table.
            if (order?.table_id || this.pos.aiteEstUnGroupe(order)) {
                this.pos.showScreen("FloorScreen");
            }
        } else if (additions.length > 1) {
            // Une panne au milieu : seulement les additions pas encore parties.
            this.dialog.add(AiteAdditionsPopup, {
                orders: additions.slice(rang),
                dejaImprimees: rang,
            });
        } else {
            this.dialog.add(BillScreen);
        }
    },
});
