/** Le rapport avant fermeture à l'écran de la caisse (18.0.1.0.26 ;
 * demande du Messager du 20/12/2026 : « Je veux le rapport complet avant
 * fermeture […] car il y a eu beaucoup de manquants »).
 *
 * Le rapport vient du serveur, déjà rendu (`pos.session.aite_rapport_fermeture`,
 * gabarit `aite_pos_restaurant.rapport_fermeture_contenu`, 80 mm) : la
 * fenêtre l'affiche tel quel (aucun gabarit en double dans la caisse) et
 * « J'imprime le rapport » l'envoie à l'imprimante de tickets de la caisse,
 * comme un ticket (`printer.printHtml`), ou, sans imprimante, à l'impression
 * du navigateur (règle `@page` du ticket de 80 mm, restaurant.scss). */
import { Component, markup, useState } from "@odoo/owl";
import { Dialog } from "@web/core/dialog/dialog";
import { useService } from "@web/core/utils/hooks";
import { TEXTES } from "@aite_pos_restaurant/utils/messages";

export class AiteRapportFermeturePopup extends Component {
    static template = "aite_pos_restaurant.AiteRapportFermeturePopup";
    static components = { Dialog };
    static props = {
        html: String,
        session: { type: String, optional: true },
        close: Function,
        getPayload: { type: Function, optional: true },
    };

    setup() {
        this.printer = useService("printer");
        this.textes = TEXTES;
        this.contenu = markup(this.props.html);
        this.state = useState({ enCours: false });
    }

    get titre() {
        return TEXTES.rapportFermetureTitre(this.props.session || "");
    }

    async imprimer() {
        if (this.state.enCours) {
            return;
        }
        this.state.enCours = true;
        try {
            const ticket = document.createElement("div");
            ticket.className = "pos-receipt aite-rf-ticket";
            ticket.innerHTML = this.props.html;
            await this.printer.printHtml(ticket, { webPrintFallback: true });
        } finally {
            this.state.enCours = false;
        }
    }
}
