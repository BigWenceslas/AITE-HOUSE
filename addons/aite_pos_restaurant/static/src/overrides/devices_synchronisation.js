/** Le plan suit ce qui arrive d'un autre poste (plusieurs groupes sur une
 * même table).
 *
 * Quand un autre poste enregistre une addition, Odoo prévient ce poste, qui
 * relit le serveur (`readDataFromServer`). Une table qui reçoit sa propre
 * addition se redessine seule. Un groupe (« 12B ») est une addition SANS
 * table : rien ne redessinait le plan à son arrivée. Le poste connaissait le
 * groupe en moins d'une seconde (toucher la table ouvrait bien la fenêtre
 * « quel groupe ? »), mais la pastille « ×2 » et la pastille rouge du groupe
 * n'apparaissaient qu'au tic suivant de la minuterie du plan, jusqu'à
 * 30 secondes plus tard (constat de l'essai à deux tablettes).
 *
 * Après chaque relecture du serveur, le plan est donc redessiné tout de
 * suite, par le tic de sa minuterie (`aiteTic`). La fusion d'Odoo
 * (`processDynamicRecords`) n'est pas touchée. Hors du service à table
 * contrôlé, rien ne change. */
import { patch } from "@web/core/utils/patch";
import DevicesSynchronisation from "@point_of_sale/app/store/devices_synchronisation";

patch(DevicesSynchronisation.prototype, {
    async readDataFromServer() {
        try {
            return await super.readDataFromServer(...arguments);
        } finally {
            if (this.pos.aiteActif) {
                this.pos.aiteTic();
            }
        }
    },
});
