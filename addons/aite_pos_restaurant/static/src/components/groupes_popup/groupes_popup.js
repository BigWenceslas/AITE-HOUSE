/** La fenêtre « Table 12 — quel groupe ? » (`AiteGroupesPopup` ; demande du
 * Messager : « sur une table, deux groupes qui consomment et peuvent avoir
 * deux factures séparées »).
 *
 * Elle s'ouvre quand la table touchée a deux groupes ou plus (« 12 »,
 * « 12B »…) : un gros bouton par groupe, qui dit son nom, ce qu'il porte
 * (« 3 articles · 12 500 FCFA ») et ses deux premiers produits ; un seul
 * toucher ouvre le groupe. Le même aspect que la fenêtre du code : sans
 * en-tête d'Odoo, un seul « Retour ».
 *
 * La fenêtre ne connaît pas les additions : l'appelant lui donne la liste
 * (`groupes` : `{uuid, nom, detail, produits}`) et reçoit l'`uuid` du groupe
 * touché, ou rien (« Retour »). */
import { Component } from "@odoo/owl";
import { Dialog } from "@web/core/dialog/dialog";
import { TEXTES } from "@aite_pos_restaurant/utils/messages";

export class AiteGroupesPopup extends Component {
    static template = "aite_pos_restaurant.AiteGroupesPopup";
    static components = { Dialog };
    static props = {
        titre: String,
        groupes: Array,
        getPayload: Function,
        close: Function,
    };

    setup() {
        this.textes = TEXTES;
    }

    choisir(groupe) {
        this.props.getPayload(groupe.uuid);
        this.props.close();
    }
}
