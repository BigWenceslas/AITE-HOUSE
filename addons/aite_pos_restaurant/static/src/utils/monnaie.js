/** La monnaie rendue (18.0.1.0.23), sans dépendance : essayé tel quel avec
 * Node.js (tests/restaurant/test_monnaie_js.py).
 *
 * Odoo enregistre la monnaie rendue en négatif sur le premier mode
 * d'espèces de la caisse, quel que soit le mode payé au-delà de
 * l'addition. Un montant tapé au-delà du dû sur un autre mode (« Emporté »,
 * Orange Money, Banque…) faussait donc deux comptes à la fermeture : ce mode
 * comptait le billet donné par le client, les espèces la monnaie sortie du
 * tiroir. La caisse refuse alors « Valider » : la monnaie ne se rend que sur
 * ce qui a été payé en espèces. */

/** La part de la monnaie à rendre qui dépasse les espèces payées (0 si
 * elle ne dépasse pas). `monnaie` : la monnaie d'Odoo (`get_change`) ;
 * `especes` : le total des lignes payées en espèces ; `precision` : la
 * plus petite unité de la monnaie. */
export function monnaieHorsEspeces(monnaie, especes, precision = 0.01) {
    const rendu = Number(monnaie) || 0;
    const tiroir = Math.max(Number(especes) || 0, 0);
    const exces = rendu - tiroir;
    return exces > precision / 2 ? exces : 0;
}
