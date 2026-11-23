# Agent et ses 4 outils minces

Type: grilling
Status: open
Blocked by: 03, 06

## Question

Forme de l'agent et de ses 4 outils (recherche citée, chronologie, table d'orientation, couverture) : signatures et retours des outils, boucle (nombre maximum de tours), qui produit la réponse structurée finale, comment la chronologie réutilise la recherche, où vit la vérification des citations, format de la table d'orientation et du registre de couverture. Utiliser `codebase-design`.

Contexte apporté par « Modèle de données » : corpus servi depuis `points.jsonl` / `seances.jsonl` en mémoire (ChromaDB = index dérivé) ; sortie du LLM en union discriminée à 4 variantes (sources = `point_id` + passage), enrichie en `Citation` par l'application ; chronologie triée par le code ; rapport `ingestion.json` comme entrée possible du registre de couverture.
