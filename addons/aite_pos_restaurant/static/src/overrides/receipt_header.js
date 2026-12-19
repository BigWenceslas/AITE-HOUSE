/** La société en tête du ticket (18.0.1.0.23 ; textes et règles dans
 * utils/ticket.js) : « NIU : … » au Cameroun au lieu de « N° TVA : … »,
 * « RC : … » quand le registre du commerce est rempli, rien en double avec
 * l'en-tête personnalisé de la caisse qui les dit déjà, et plus de logo
 * d'exemple « Your logo » quand la société n'a pas de vrai logo. Le même
 * en-tête sert au ticket de vente, à l'addition et au ticket d'entrée ou de
 * sortie d'espèces. */
import { patch } from "@web/core/utils/patch";
import { ReceiptHeader } from "@point_of_sale/app/screens/receipt_screen/receipt/receipt_header/receipt_header";
import {
    logoAImprimer,
    numeroFiscalAImprimer,
    texteNiu,
    texteRc,
} from "@aite_pos_restaurant/utils/ticket";

patch(ReceiptHeader.prototype, {
    get vatText() {
        return texteNiu(this.props.data.company) || super.vatText;
    },
    get aiteNumeroFiscal() {
        return numeroFiscalAImprimer(this.props.data.company, this.props.data.header);
    },
    get aiteTexteRc() {
        return texteRc(this.props.data.company, this.props.data.header);
    },
    get aiteLogo() {
        return logoAImprimer(this.props.data.company);
    },
});
