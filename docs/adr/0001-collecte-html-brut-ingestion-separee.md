# Collecte du HTML brut, ingestion séparée et rejouable

Statut : accepté (23 nov. 2026, ticket « Conception de la collecte »)

La collecte de Délibérations.be enregistre le HTML brut de chaque page, sans aucune interprétation, avec un journal des requêtes (URL, statut HTTP, horodatage, chemin, sha256). Le découpage en séances, points et passages est fait par une ingestion séparée, qui relit ces fichiers et peut être rejouée à volonté.

Raison : le site impose 120 s entre deux requêtes, donc une collecte de Hannut coûte environ 11 h, alors qu'une ingestion prend quelques secondes. On corrige l'analyse du HTML sans refaire une seule requête. En dernier recours, les pages peuvent aussi être enregistrées à la main dans le navigateur et passer par la même ingestion.

Conséquence : le corpus brut (ignoré par git, jamais redistribué) est la source de vérité. L'index ChromaDB et les modèles de données en dérivent et peuvent être reconstruits.
