# Architecture applicative : dépôt, FastAPI, MCP, coûts, Docker

Type: grilling
Status: open
Blocked by: 08

## Question

Structure du dépôt et des modules, endpoints FastAPI (question, couverture, Vérifier), transport et emplacement du serveur MCP (un outil : la recherche citée), journal des tokens et des coûts (format, stockage), Docker Compose (services, volumes pour le corpus et l'index), gestion de `.env`. Utiliser `codebase-design`.

Contexte apporté par « Agent et ses 4 outils minces » : orchestrateur `Agent.repondre(question) -> Resultat(reponse, coulisses: Trace)` à dépendances injectées (client LLM avec adapters Anthropic et faux scripté, corpus en mémoire, module de recherche `rechercher(requete, k, depuis, jusqu_a)`). FastAPI, CLI et évaluation appellent `repondre` ; le serveur MCP n'appelle que `rechercher`. La `Trace` alimente le journal des coûts. Fichiers à placer : `data/orientation.json`, `data/non_couvert.json` (dans le dépôt). Sans historique en V0 (bonus V0+). À trancher ici : ce que l'API transmet de la `Trace` à l'interface (panneau « coulisses »).

## Comments

- 30 nov. 2026, depuis « Défenses contre l'injection » : à placer ici le **plafond de dépense cumulée** (où il est compté, ce qui se passe quand il est atteint) et l'en-tête CSP `default-src 'self'` ; rendu du texte du LLM en texte brut échappé côté interface ; `Trace` persistée sans question, fragments ni réponse.
- 30 nov. 2026, depuis « Recherche : découpage pour l'index » : **embeddings locaux** (Qwen3-Embedding-0.6B via `sentence-transformers`, ~1,2 Go de poids) : nouvelles dépendances `sentence-transformers` et torch ; à trancher ici : torch **processeur seul** dans l'image Docker (environ 1 Go au lieu de 2,5 Go avec CUDA ; GPU dans Docker non vérifié, peut demander `sudo`), cache des poids du modèle (volume, téléchargement au build ou au premier lancement), durée de l'indexation sur processeur à mesurer. Pas de `bm25s` en V0.
- 30 nov. 2026, depuis « Refus » : gabarits des refus et de l'aide dans un seul module de constantes, testés ; erreurs techniques (question > 500 caractères, API, plafond de dépense) → message et code HTTP distincts d'un refus ; **l'affichage de la `Trace` dans les coulisses doit être clair, même pour Benj** (remarque de Benj).
- 30 nov. 2026, depuis « Évaluation » : (1) **Python 3.14** pour le projet (`requires-python = ">=3.14,<3.15"`, `.python-version`, image Docker en 3.14 ; pas 3.15 : onnxruntime, requis par chromadb, n'a pas de wheel 3.15). L'image de collecte qui tourne sur le serveur du proche (3.12) n'est pas à changer en cours de collecte. (2) **Modèle et clé API changeables sans toucher au code** (remarque de Benj, en cas de souci technique) : lus depuis l'environnement (`.env`), le modèle aussi en option (`--modele` pour l'évaluation) ; prévoir le prix d'un modèle inconnu de la table de coûts. (3) **Date du jour injectée** dans l'agent (horloge en dépendance), fixée par l'évaluation. (4) La `Trace` **en mémoire** liste les `point_id` renvoyés par chaque appel d'outil (rappel des points récupérés) ; la `Trace` persistée reste sans fragments. (5) `eval/resultats/` ignoré par Git, `eval/resumes/` versionné.
