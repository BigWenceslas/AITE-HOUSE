/** Ce qui est parti en cuisine ou au bar, d'après la caisse (spécification,
 * partie 4.1 ; incrément 4).
 *
 * `quantiteEnvoyee(line)` : la somme des `quantity` de
 * `order.last_order_preparation_change.lines` dont la clé commence par
 * l'`uuid` de la ligne (la clé peut porter la note). C'est une donnée
 * enregistrée et partagée entre les postes ; `saved_quantity`, elle, n'est
 * qu'en mémoire du poste. Le serveur tient sa propre quantité envoyée
 * (`aite_qte_envoyee`), qui fait foi pour l'annulation (R26). */
export function quantiteEnvoyee(line) {
    const lignes = line?.order_id?.last_order_preparation_change?.lines || {};
    let total = 0;
    for (const [cle, entree] of Object.entries(lignes)) {
        if (cle.startsWith(line.uuid) || entree?.uuid === line.uuid) {
            total += Number(entree?.quantity) || 0;
        }
    }
    return total;
}

/** La part envoyée de la ligne : jamais plus que sa quantité. */
export function partEnvoyee(line) {
    return Math.max(0, Math.min(line.get_quantity(), quantiteEnvoyee(line)));
}

/** Vrai si l'addition porte un produit dont une part n'est jamais partie en
 * cuisine ou au bar (quantité positive au-delà de la part envoyée). Une
 * addition vide, ou dont tout est parti, rend faux. Sert avant d'annuler
 * une addition (18.0.1.0.26, contrôle du 20/12/2026) : ces produits doivent
 * être connus du serveur pour qu'il trace « Annulée sans envoi ». */
export function porteDuNonEnvoye(order) {
    return (order?.lines || []).some(
        (line) => line.get_quantity() - partEnvoyee(line) > 0.0001
    );
}

/** La date d'un envoi en cuisine ou au bar (`metadata.serverDate` de
 * `last_order_preparation_change`, « AAAA-MM-JJ HH:MM:SS », en UTC) :
 * `maintenant`, l'heure du poste, mais jamais avant `precedente`, la date de
 * l'envoi que le poste connaît (celle que le serveur a posée à son heure).
 *
 * Odoo 18 publié après mars 2025 (pas celui du 19/03/2025) date l'envoi
 * avec l'horloge du poste, et son serveur refuse un envoi daté d'avant le
 * dernier qu'il a enregistré (« Preparation changes were outdated ») : il
 * garde alors l'ancien et la caisse recharge l'addition, articles « à
 * envoyer ». Une tablette qui retarde sur le serveur voyait ainsi refusé
 * tout ajout à une addition déjà envoyée (R29 à chaque toucher, constat du
 * Messager du 19/12/2026). Daté au plus tôt de l'envoi connu, l'envoi
 * passe ; un envoi plus récent fait entre-temps par un autre poste reste
 * plus récent, et le serveur le garde (R29, voulu). Une date illisible :
 * `maintenant`. */
export function dateDEnvoi(maintenant, precedente) {
    const forme = /^\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2}$/;
    if (
        typeof maintenant === "string" &&
        typeof precedente === "string" &&
        forme.test(maintenant) &&
        forme.test(precedente) &&
        precedente > maintenant
    ) {
        return precedente;
    }
    return maintenant;
}
