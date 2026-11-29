# Recherche : découpage pour l'index, sémantique ou hybride

Type: prototype
Status: open
Blocked by: 02, 03, 04, 05

## Question

Sur le corpus réel de Hannut : faut-il indexer le point entier ou des morceaux (exposé, considérants, articles) ? Recherche sémantique seule ou hybride ? Quel modèle d'embeddings ? Critère : rappel de **tous** les points de référence « écoles communales » et ATL (critère de succès 3), mesuré par un prototype jetable.

Contexte apporté par « ChromaDB en local : recherche hybride possible ? » : pas d'hybride natif en local. Options à comparer : dense seul ; dense + `bm25s` fusionnés par RRF ; expansion de requête (synonymes, acronymes comme ATL) ; matière utilisée comme indice, jamais comme filtre (règle validée le 15 nov.). L'ajout de `bm25s` est une nouvelle dépendance, à valider par Benj.

Contexte apporté par « Écrire et lancer la collecte de Hannut » : corpus réel complet dans `data/raw/deliberations/hannut/` (11 séances, 317 points, HTML brut, un fichier par point dans le dossier de sa séance) ; `collecte.jsonl` donne pour chaque page l'URL, le chemin et le sha256.

Contexte apporté par « Modèle de données » : aucune frontière HTML entre exposé, visas et dispositif ; l'exposé est calculé (avant le premier « Vu / Considérant / Sur proposition »), le dispositif commence à « DÉCIDE » (à découper seulement si le prototype le justifie). Métadonnées de fragment fixées : `point_id`, `seance_id`, `commune`, `date` (entier), `numero`, `matiere`, `statut` ; id `<point_id>#<n>`.
