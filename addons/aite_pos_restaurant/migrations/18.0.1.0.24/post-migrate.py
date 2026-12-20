# -*- coding: utf-8 -*-
"""Mise à niveau vers 18.0.1.0.24 : une couleur par envoi.

Le numéro du dernier envoi (``pos.order.aite_numero_envoi``) est une colonne
nouvelle, à 0 partout. Une addition encore en cours au moment de la mise à
niveau, dont des produits sont déjà partis en cuisine ou au bar, n'est pas
« ouverte sans envoi » : elle prend le numéro 1 (couleur du premier envoi).
Les additions réglées ou annulées ne sont pas touchées."""


def migrate(cr, version):
    if not version:
        return
    cr.execute("""
        UPDATE pos_order commande
           SET aite_numero_envoi = 1
         WHERE commande.state = 'draft'
           AND COALESCE(commande.aite_numero_envoi, 0) = 0
           AND EXISTS (SELECT 1 FROM pos_order_line ligne
                        WHERE ligne.order_id = commande.id
                          AND (COALESCE(ligne.aite_qte_envoyee, 0) > 0
                               OR COALESCE(ligne.aite_qte_preparation, 0) > 0))
    """)
