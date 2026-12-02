# Relecture d'E4 — Réponses, outils et agent avec le faux client

Préparée le 2 déc. 2026. Environ 1 750 lignes de code (dont 570 pour `agent/agent.py`) et 1 130 de tests. Priorité de relecture (règles du plan) : `agent/agent.py`, puis `agent/outils.py`, puis la vérification dans `_verifier`.

## Déjà tranché par Benj (2 déc. 2026, en début d'étape)

- **Limites par élément**, pas sur toute la réponse : passage > 80 mots ou affirmation > 300 caractères = source ou affirmation retirée (compte pour l'essai correctif) ; `orientation_id` interdit ou `sujet` > 80 caractères = champ retiré et journalisé. Donc **pas de validateur Pydantic** sur ces limites : `MAX_MOTS` reste dans `trouver_extrait` (point laissé par E3, réglé ainsi).
- **Sortie invalide** : une reformulation sans outils, hors budget, puis erreur `sortie_invalide`.
- **Chronologie** du plus récent au plus ancien.

## Ordre de lecture

### 1. `src/seance_publique/agent/agent.py` (le cœur)

Le docstring du module donne les 6 étapes ; le code les suit dans l'ordre.

- `repondre` : seule méthode publique. Une erreur technique lève `ErreurAgent` (code, message des gabarits, `Trace` attachée) ; elle n'est jamais un `Refus`. Une ligne du journal des coûts dans tous les cas, erreur comprise.
- `_repondre` : limites de la question, puis commune (champ `commune` prioritaire, sinon détection, sinon `ChoixCommune` **sans appel au LLM**).
- `_appeler` : plafond vérifié **avant** chaque appel, avec ce que la question a déjà dépensé.
- `_boucle` : 4 tours avec outils, puis un appel sans outils (`budget_epuise`).
- `_citee` et `_verifier` : retraits, un seul essai correctif, `citation_non_verifiee` si rien ne survit.
- Python : `match llm: case RefusLLM(): …` est du *pattern matching* sur la classe (proche d'un `instanceof` en cascade, mais mypy vérifie que les 4 cas de l'union sont traités).

### 2. `src/seance_publique/agent/outils.py`

- Arguments validés par Pydantic (`extra="forbid"` : un argument `commune` inventé par le LLM est refusé), dates entre 2000 et la date du jour (passée par le *contexte de validation* de Pydantic, l'équivalent d'une option passée au validateur Symfony).
- Le filtre `commune` vient du code (`executer(appel, communes, …)`), jamais des arguments.
- `timeline` : 400 fragments, le premier de chaque point est son meilleur, 40 points au plus (dédoublonnage demandé par la relecture d'E2).

### 3. `src/seance_publique/agent/client.py` et `faux_client.py`

- Le *seam* du LLM : de petits types à nous (`RequeteLLM`, `ReponseClient`…), calqués sur l'API Messages. `ClientLLM` est un `Protocol` (contrat structurel, sans `implements`).
- `ReponseClient.brut` : contenu propre à l'adaptateur, renvoyé tel quel à l'appel suivant (les blocs de réflexion de Haiku 5.5 doivent revenir inchangés). L'agent ne le lit jamais.

### 4. `src/seance_publique/reponses.py`, `agent/trace.py`, `couts.py`

- Couche LLM sans aucun message libre ; couche API avec `Citation`, `ChoixCommune`, gabarits (un par motif) et messages d'erreur.
- `Trace` : étapes ordonnées (`commune`, `llm`, `outil`, `verification`, `retrait`) et totaux calculés.
- `couts.py` : `Tarifs` lus dans `config/tarifs.toml` (fichier invalide = `TarifsInvalides`), modèle inconnu = coût `None` mais compté au tarif le plus cher pour le plafond ; `JournalCouts` (fichier ou mémoire).

### 5. Tests : `tests/test_agent.py` (puis `agent_fictif.py`, `test_outils.py`, `test_reponses.py`, `test_couts.py`)

Les noms des tests se lisent comme une spécification. Deux communes fictives, une fausse recherche par mots communs, une table d'orientation fictive.

## Choix faits seul (à valider)

1. **Seam à nous** plutôt que les types du SDK Anthropic : le faux client et les tests restent simples, l'adaptateur d'E5 traduit.
2. **`ChoixCommune` et les erreurs sont journalisés** (coût 0 s'il n'y a pas eu d'appel) : « une ligne par appel à `repondre` ».
3. **Appel d'outil au tour forcé** (sans outils) = `sortie_invalide` directement, sans reformulation (l'historique contiendrait un appel d'outil sans résultat, refusé par l'API).
4. **Essai correctif** : si la correction est invalide, on garde les survivants de la première réponse ; si elle change de type (un refus par exemple), elle est acceptée, vérifiée, sans deuxième correction.
5. **Fuite du prompt (8 mots)** : affirmation retirée **sans** essai correctif (on ne redemande pas au LLM) ; `sujet` retiré.
6. **Ligne de couverture** : communes de la question ; le refus `non_couvert` montre toutes les communes couvertes ; nom de la commune après la date d'une séance incomplète seulement si la question porte sur plusieurs communes.
7. **Aide à reformuler** : thèmes du LLM gardés s'ils correspondent exactement (sans casse ni accents) à une matière **de la commune choisie** ; sinon, les 8 premières matières de la commune.
8. **`citation_non_verifiee`** : liens vers les points que le LLM a tenté de citer, puis vers les points récupérés, 5 au plus.
9. **`refus_sans_recherche`** : une recherche aux arguments invalides ne compte pas comme une recherche.
10. **`coverage()`** renvoie les matières de tout le corpus, pas seulement de la commune choisie (à revoir si le LLM s'y perd).
11. **`max_tokens` = 16 000** (Haiku 5.5 réfléchit par défaut et la réflexion compte dans `max_tokens`) ; à confirmer au premier appel réel (E5).
12. **Date du jour** tirée d'une horloge UTC : entre minuit et 1 h ou 2 h (heure belge), la date donnée au LLM est celle de la veille. Sans effet pratique ; à changer si tu préfères l'heure de Bruxelles.
13. `verification.py` : `compter_mots` extrait de `trouver_extrait` (sans changement de comportement) pour distinguer « passage trop long » de « introuvable » dans les coulisses.
14. `rechercher(…, communes=[])` renvoie `[]` sans interroger ChromaDB (qui refuse un `$in` vide).

## Points ouverts

1. **`</question>` dans la question** n'est pas neutralisé : un citoyen peut « fermer » la balise. Le prompt (E5) dit que tout ce qui est dans `<question>` est une donnée ; proposition : remplacer `<` et `>` de la question par des équivalents typographiques avant l'envoi. À trancher avec le prompt.
2. **« transport scolaire »** est toujours étendu en termes scolaires (relecture d'E2) : sans changement en E4 ; à observer avec le jeu de test (E6) et la ligne « transport scolaire » de la vraie table d'orientation.
3. **Prompt système provisoire** (`agent/prompt.py`) : quelques lignes pour faire tourner l'agent ; le vrai texte est l'objet d'E5 (§7 de la conception).

## Limites connues (reportées dans les fiches E5 et E6 du plan)

- **Adaptateur Anthropic absent** (E5) : la combinaison `output_config.format` + outils et `max_tokens` = 16 000 (choix 11) ne seront vérifiés qu'au premier appel réel. Repli prévu (§11 de la conception) si la combinaison échoue.
- **Prompt système provisoire** et **`</question>`** : points ouverts 1 et 3, à traiter en E5.
- **« transport scolaire »** : point ouvert 2, à juger en E6.

## Vérifié sur le vrai corpus (faux LLM, aucun crédit)

- `eval/rappel_reference.py` passe désormais par le vrai filtre `communes` : 29/29 dans les 40 premiers (rang 40 ; 36 pour la question du scénario), 4 bonus, identique à E2.
- `timeline` sur la question du scénario, filtre Hannut : 400 fragments = 200 points distincts, et **les mêmes 40 premiers points** que le classement complet.
- Scénario : `ChoixCommune` (Braives, Hannut, Hélécine, Lincent, Wasseiges), puis `commune="hannut"` → 5 passages copiés des résultats de `timeline`, tous vérifiés, chronologie du 19 nov. au 15 oct. 2026.
- Lignes de couverture réelles : séances incomplètes de Lincent (28 mai) et de Wasseiges (24 fév., 21 avr., 26 mai 2026).
