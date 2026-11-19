# ChromaDB en local : recherche hybride possible ?

Type: research
Status: resolved
Blocked by: 

## Question

Que permet ChromaDB (version locale actuelle, client Python, mode persistant) pour une recherche hybride : recherche plein texte ou BM25, vecteurs creux, filtres de métadonnées (dates, statut), combinaison des scores ? Sinon, quelle solution légère combine BM25 (ex. `rank-bm25`) et ChromaDB ? Contraintes d'usage dans Docker Compose.

## Answer

Résolu le 19 nov. 2026 par un sous-agent de recherche (doc, code source et tests contre chromadb 1.5.9 en mode embarqué et dans Docker). Note complète : `docs/research/chromadb-hybride.md` sur la branche locale `research/chromadb-hybride` (commit f4ce256, jamais fusionnée).

- **Pas de recherche hybride native en local** : `search()`, `Rrf` et les index creux (BM25, SPLADE) sont réservés à Chroma Cloud, et refusés en local. ⚠️ Prévu, sans date.
- **Ce qui marche en local** : recherche dense (`query`), filtres `where`, `where_document` (`$contains`, `$regex`). Ce dernier cherche des sous-chaînes, sans score, en tenant compte de la casse et des accents.
- **Dates** : `$gt`/`$lt` n'acceptent que des nombres. Il faut stocker la date de séance en entier (ex. 20250312).
- **Hybride léger possible** : `bm25s` (mots vides français intégrés) + racinisateur Snowball français + fusion RRF (k=60). Il faut retirer les accents au corpus et aux requêtes. Coût : deux index à garder synchrones et une dépendance de plus. `ChromaBm25EmbeddingFunction` est inutilisable en français (racinisateur anglais codé en dur).
- **Rappel « écoles »** : ni le BM25 ni le dense ne relient seuls « ATL » à « accueil temps libre » ou « établissement scolaire » à « école ». Pistes : expansion de requête, matière comme indice, regex. ⚠️ Hypothèse à mesurer.
- **Docker** : épingler `chromadb/chroma:1.5.9` (le tag `latest` est une pré-version), volume sur `/data`, port 8000. Pas de curl dans l'image, donc pas de healthcheck classique. Le conteneur tourne en root.
