# Agent et ses 4 outils minces

Type: grilling
Status: resolved
Blocked by: 03, 06

## Question

Forme de l'agent et de ses 4 outils (recherche citée, chronologie, table d'orientation, couverture) : signatures et retours des outils, boucle (nombre maximum de tours), qui produit la réponse structurée finale, comment la chronologie réutilise la recherche, où vit la vérification des citations, format de la table d'orientation et du registre de couverture. Utiliser `codebase-design`.

Contexte apporté par « Modèle de données » : corpus servi depuis `points.jsonl` / `seances.jsonl` en mémoire (ChromaDB = index dérivé) ; sortie du LLM en union discriminée à 4 variantes (sources = `point_id` + passage), enrichie en `Citation` par l'application ; chronologie triée par le code ; rapport `ingestion.json` comme entrée possible du registre de couverture.

Contexte apporté par « Vérification des citations mot pour mot » : la vérification est une fonction pure du domaine `trouver_extrait(point, passage) -> Extrait | None`, appelée par l'orchestrateur après validation Pydantic de la sortie du LLM et avant la construction des `Citation` ; l'orchestrateur retire sources et affirmations non vérifiées et fait **un seul** essai correctif (liste des passages introuvables renvoyée au LLM). Passage : extrait continu, 80 mots au plus. Aucune restriction sur l'origine du `point_id` (signal journalisé seulement).
- 30 nov. 2026, depuis « Refus » : pas de routeur ; `coverage()` appelé avant toute recherche si la question nomme une commune, une institution ou une période ; `personne_privee` et `opinion` décidés sans outil ; au tour forcé, mêmes règles. `Trace` : drapeaux `refus_sans_recherche` et `budget_epuise`, champ `erreur`.

## Answer

Tranché avec Benj le 23 nov. 2026 (grilling), tout validé.

**Faits (doc de l'API Anthropic, skill `claude-api`, 23 nov. 2026)** : ✅ les sorties structurées (`output_config.format`) acceptent `anyOf` (donc l'union discriminée), sur Haiku 5.5, Sonnet 5.5 et Opus 5.5 ; `maxLength` et les contraintes numériques ne sont pas imposées par l'API (le SDK Python les valide côté client). ✅ Opus 5.5 et Sonnet 5.5 refusent l'appel forcé d'un outil (`tool_choice` `any` / `tool` → 400). ⚠️ La combinaison `output_config.format` + outils dans une même boucle est supposée, pas montrée par la doc : à vérifier au premier essai de code.

**Décisions** :
1. **Outils minces, un seul LLM rédacteur** : les outils ne font que récupérer des données (fragments, table, registre), sans LLM. L'agent seul rédige la réponse structurée. Précise Q25 (« la chaîne RAG devient un outil ») sans changer le périmètre. Le serveur MCP expose le même outil de recherche : il renvoie des passages et leurs métadonnées de citation, c'est le client MCP qui rédige.
2. **Réponse finale** : le dernier tour est contraint par `output_config.format` sur l'union de la couche LLM (`ReponseCourte | Chronologie | Refus | AideReformuler`) ; la boucle s'arrête sur `stop_reason == "end_turn"` ; Pydantic valide ensuite (dont la limite de 80 mots). Repli si l'essai échoue : un outil `repondre` en `strict: true`, avec détection et relance d'une réponse en texte libre.
3. **Budget de la boucle** : au plus 4 tours avec outils (appels parallèles permis dans un tour) ; au-delà, un dernier appel sans outils (`tool_choice: none`) demande de répondre avec ce qui a été récupéré. L'essai correctif de la vérification (un seul) est hors budget et sans outils.
4. **Les 4 outils** (noms en anglais, prompts en anglais selon H7) :
   - `search_passages(query, date_from?, date_to?)` : les k meilleurs fragments, chacun avec `point_id`, date de séance, n° de point, intitulé, matière, statut, texte. Pas de filtre par matière (indice, jamais filtre) ; pas de paramètre `commune` en V0 (ajouté en V1 si d'autres communes arrivent). k fixé par le code, choisi par « Recherche : découpage pour l'index ».
   - `timeline(topic, date_from?, date_to?)` : même recherche avec un k plus large, regroupée par point (une entrée par point avec ses meilleurs fragments), triée par date, au plus N points. Le tri final de la Chronologie reste fait par l'application.
   - `orientation_table()` : sans argument, renvoie toute la table ; le LLM choisit la ligne.
   - `coverage()` : sans argument, renvoie le registre de couverture et la liste des matières présentes (pour l'Aide à reformuler).
   - Derrière : un seul module de recherche `rechercher(requete, k, depuis, jusqu_a) -> list[Fragment]`, partagé par `search_passages`, `timeline` et le serveur MCP.
5. **Table et registre restent des outils** (périmètre validé, objectif de la grille, choix d'outil visible dans les coulisses), alors que le test de suppression les montre peu profonds. Correction notée d'avance : si l'évaluation montre des refus « non couvert » manqués, ajouter au prompt système une seule ligne de couverture.
6. **Formats** :
   - Table d'orientation : `data/orientation.json`, dans le dépôt (écrite à la main, pas du corpus), validée par Pydantic au chargement. Ligne : `sujet`, `exemples`, `niveau` (commune, province, région, communauté, fédéral), `organisme`, `source_url`, `consulte_le`.
   - Registre de couverture : partie couverte calculée au démarrage depuis `seances.jsonl` et `ingestion.json` (commune, institution, première et dernière séance, nombre de séances et de points, séances incomplètes) ; liste « non couvert » écrite à la main dans `data/non_couvert.json` (collège, CPAS, zone de police, intercommunales, asbl communales, autres communes, autres niveaux de pouvoir).
7. **Une question à la fois, sans historique** en V0. L'historique de conversation devient le **premier bonus (V0+)**, avant V1, mais il ne fait pas partie de la V0 minimale pour le jury (`Cadrage_V0.md` §4).
8. **Orchestrateur** : un module profond, `Agent.repondre(question) -> Resultat(reponse: ReponseAPI, coulisses: Trace)`. À l'intérieur : boucle → validation Pydantic → `trouver_extrait` par source → retraits → essai correctif éventuel → construction des `Citation` → tri de la Chronologie → filtrage des thèmes proposés. Dépendances injectées : client LLM, corpus en mémoire, module de recherche. Seam du LLM avec deux adapters : Anthropic et un faux client scripté pour les tests (toute la logique de retrait et de correction testée sans crédit). FastAPI, la ligne de commande et l'évaluation appellent `repondre` ; le serveur MCP n'appelle que `rechercher`.
9. **`Trace` (coulisses)** : par appel d'outil, nom, arguments, nombre de résultats, durée ; par appel au LLM, tokens en entrée, en sortie, lus en cache, coût calculé ; durée totale ; bilan de vérification (vérifiées au 1er essai, retirées, essai correctif fait ou non, « cité sans avoir été récupéré », passages de moins de 5 mots) ; modèle utilisé. La même `Trace` alimente le journal des coûts et le script d'évaluation. L'affichage précis relève de l'implémentation.

Glossaire : pas de nouveau terme du domaine (outils, `Trace`, `Fragment` sont des notions techniques). Pas d'ADR : la forme de l'agent se change sans migration de données (une boucle et des adapters), et le choix des outils minces suit directement le périmètre validé.

## Comments

- 30 nov. 2026, depuis « Défenses contre l'injection » : `data/orientation.json` reçoit un champ `id` par ligne (référencé par `orientation_id` dans le refus) ; arguments d'outils validés par Pydantic (`query` / `topic` ≤ 200 caractères, dates ISO), un argument invalide renvoie une erreur d'outil qui compte dans les 4 tours.
- 30 nov. 2026, depuis « Recherche : découpage pour l'index » : `search_passages` renvoie k = 8 fragments ; `timeline` au plus 40 points, chaque entrée = intitulé + meilleur fragment ; `rechercher` applique une **table d'expansion de requête** écrite à la main (motif → termes) avant l'encodage, recherche dense seule (Qwen3-Embedding-0.6B local), fragments d'environ 300 mots avec intitulé en tête.
