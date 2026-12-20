# -*- coding: utf-8 -*-
"""Modes de paiement réservés au manager en caisse (AH-02 ; spécification,
partie 4.2).

Un mode « payer plus tard » (ardoise, compte client) n'est proposé qu'au
manager. La note de chambre d'``aite_hotel_pos_link`` (``is_room_charge``),
qui est aussi un mode « payer plus tard », reste proposée : ce champ n'étant
pas chargé en caisse, c'est le serveur qui marque chaque mode
(``_aite_reserve_manager``). ``getattr`` : le module hôtelier n'est pas une
dépendance (AH-12).

« À compter à part » (18.0.1.0.26, rapport avant fermeture) : un mode de
banque dont l'argent est reçu en main et compté à part du tiroir (« Emporté »
du Messager) ; le rapport le range sous « À compter à part » au lieu de « À
rapprocher » (relevé du téléphone, du terminal ou de la banque).
"""
from odoo import fields, models


class PosPaymentMethod(models.Model):
    _inherit = 'pos.payment.method'

    aite_a_compter = fields.Boolean(
        string="À compter à part à la fermeture",
        help="Coché : l'argent de ce mode est reçu en main (billets) mais n'entre "
             "pas dans le tiroir des espèces (ex. « Emporté ») ; le rapport avant "
             "fermeture le range sous « À compter à part ». Décoché : un mode à "
             "rapprocher d'un relevé (Orange Money, Mobile Money, carte, banque).")

    def _is_write_forbidden(self, fields):
        """« À compter à part » ne sert qu'au rapport : il se change même
        quand une session ouverte utilise le mode (Odoo n'y permet que le
        rang)."""
        return super()._is_write_forbidden(set(fields) - {'aite_a_compter'})

    def _load_pos_data(self, data):
        res = super()._load_pos_data(data)
        config = self.env['pos.config'].browse(data['pos.config']['data'][0]['id'])
        if not config._aite_actif():
            return res
        modes = {mode.id: mode for mode in self.browse([m['id'] for m in res['data']])}
        for valeurs in res['data']:
            mode = modes[valeurs['id']]
            valeurs['_aite_reserve_manager'] = bool(
                mode.type == 'pay_later' and not getattr(mode, 'is_room_charge', False))
        return res
