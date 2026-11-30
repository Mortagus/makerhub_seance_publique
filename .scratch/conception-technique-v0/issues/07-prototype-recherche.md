# Recherche : découpage pour l'index, sémantique ou hybride

Type: prototype
Status: resolved
Blocked by: 02, 03, 04, 05

## Question

Sur le corpus réel de Hannut : faut-il indexer le point entier ou des morceaux (exposé, considérants, articles) ? Recherche sémantique seule ou hybride ? Quel modèle d'embeddings ? Critère : rappel de **tous** les points de référence « écoles communales » et ATL (critère de succès 3), mesuré par un prototype jetable.

Contexte apporté par « ChromaDB en local : recherche hybride possible ? » : pas d'hybride natif en local. Options à comparer : dense seul ; dense + `bm25s` fusionnés par RRF ; expansion de requête (synonymes, acronymes comme ATL) ; matière utilisée comme indice, jamais comme filtre (règle validée le 15 nov.). L'ajout de `bm25s` est une nouvelle dépendance, à valider par Benj.

Contexte apporté par « Écrire et lancer la collecte de Hannut » : corpus réel complet dans `data/raw/deliberations/hannut/` (11 séances, 317 points, HTML brut, un fichier par point dans le dossier de sa séance) ; `collecte.jsonl` donne pour chaque page l'URL, le chemin et le sha256.

Contexte apporté par « Modèle de données » : aucune frontière HTML entre exposé, visas et dispositif ; l'exposé est calculé (avant le premier « Vu / Considérant / Sur proposition »), le dispositif commence à « DÉCIDE » (à découper seulement si le prototype le justifie). Métadonnées de fragment fixées : `point_id`, `seance_id`, `commune`, `date` (entier), `numero`, `matiere`, `statut` ; id `<point_id>#<n>`.

## Answer

Tranché avec Benj le 30 nov. 2026 (prototype), tout validé. Prototype jetable : `prototypes/recherche/` sur la branche locale `prototype/recherche` (commit ba93a38, jamais fusionnée ni poussée) ; tableau complet dans `prototypes/recherche/resultats/resultats.md`.

**Liste de référence du critère 3** (validée point par point par Benj, `prototypes/recherche/reference.json`) :
- **Obligatoire, 29 points** : enseignement fondamental communal (cadre, encadrement, vacances d'emplois, direction de Hannut III, nouvelles classes, travaux, organisation générale), **Académie Julien Gerstmans** (communale, donc obligatoire), ATL (CCA, 4 points du site de La Saline), COPALOC, budget de l'asbl L'Éveil (garderies dans toutes les écoles).
- **Bonus, 8 points, mesurés sans seuil** : subventions aux écoles d'autres réseaux (Orchidées, Athénée, Collège Sainte-Croix), asbl « Aux Sources » (accrochage scolaire), représentation dans L'Éveil, deux points « Information(s) » (rapport de la coordination ATL, population scolaire), hall sportif partagé avec les écoles.
- Écartés : école des jeunes du club de foot, robotique, composition des commissions, développement rural.

**Mesures** (corpus réel, 317 points ; grille découpage × mode × modèle × expansion, environ 20 min sur la RTX 4060, sans crédit LLM) :
- Requête « écoles communales » : les 25 points scolaires sont dans les 30 premiers ; les **4 points ATL** (CCA, La Saline) restent entre le 40e et le 60e rang, quel que soit le réglage. La requête « accueil temps libre » les met dans le top 5.
- **L'expansion de requête est le facteur décisif** (Qwen3, 300 mots, une seule requête « écoles communales ») : dense sans expansion, rang 84 pour 29/29 ; dense avec une expansion qui inclut l'ATL, **rang 40** ; RRF, rang 32 ; BM25, rang 37. Deux appels (« écoles » + « ATL », 30 points chacun) donnent aussi 29/29 en dense seul.
- Qwen3-Embedding-0.6B bat bge-m3 presque partout. Les fragments de ~300 mots avec intitulé (1 022 fragments, 268 mots en moyenne) battent le point entier (317) et le paragraphe (13 948 fragments trop courts, du bruit).

**Décisions** :
1. **Modèle d'embeddings** : Qwen3-Embedding-0.6B, **local** (Benj a confirmé le local plutôt que Voyage : gratuit, pas de deuxième fournisseur ni de compte, un seul flux de données vers un tiers dans la note légale, marche hors ligne). Le LLM reste Anthropic, distant, avec journal des coûts : rien ne change de ce côté.
2. **Découpage** : paragraphes regroupés en fragments d'environ 300 mots, **intitulé du point recopié en tête** de chaque fragment ; id `<point_id>#<n>` ; métadonnées de « Modèle de données ». Pas de découpage spécial du dispositif (« DÉCIDE ») : non justifié par la mesure.
3. **Recherche dense seule**, sans `bm25s` : l'hybride ne gagne que 8 rangs pour une dépendance et un deuxième index. **Correctif noté d'avance** : passer en RRF si l'évaluation montre des points manqués.
4. **Expansion de requête** : table écrite à la main (motif → termes ajoutés), appliquée dans le module `rechercher` (donc aussi pour le serveur MCP) ; elle inclut « école → enseignement, académie, accueil temps libre, ATL, garderies », le citoyen ne disant jamais « ATL ».
5. **Tailles** : `timeline` renvoie **40 points au plus**, chaque entrée réduite à l'intitulé et au meilleur fragment (environ 15 000 tokens par appel) ; `search_passages` renvoie **k = 8 fragments**.

**Réserves** :
- ⚠️ **Surapprentissage** : la table d'expansion a été écrite en connaissant la liste de référence ; le 100 % est optimiste. Le jeu de test doit couvrir d'autres sujets pour vérifier qu'elle ne biaise rien ailleurs.
- ⚠️ **GPU dans Docker non vérifié** ; encodage sur processeur seul non mesuré (une phrase par question : a priori négligeable ; indexation de ~1 000 fragments : à mesurer).
- Les 40 premiers points contiennent des intrus (club de foot, composition des commissions…) : voulu, l'agent trie et la vérification des citations empêche l'invention.

Pas d'ADR : l'index est dérivé et reconstructible (ADR 0001), changer de modèle, de découpage ou de mode ne demande qu'une réindexation. Glossaire inchangé (fragment et expansion sont des notions techniques).
