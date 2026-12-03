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

## Décisions de la relecture (3 déc. 2026, avec Benj)

- **Exception inattendue dans `repondre`** (Validé) : journalisée dans le journal des coûts (issue `erreur_interne`) puis relancée ; principe général : toute erreur ou exception est journalisée, sans message technique vers l'interface.
- **Journalisation des erreurs** (Validé) : module `logging` (un *logger* par module), pile d'appels écrite pour l'exception inattendue, jamais la question, les fragments ni la réponse ; en E7, gestionnaire global de l'API = message générique en vouvoiement.
- **Attribut `code`** de `_Interruption` et `ErreurAgent` déclaré au niveau de la classe (avertissement PyCharm, mypy ne signalait rien) : modification faite par Benj pendant la relecture.
- **Docstrings** (Validé) : style Google (`Args:`, `Returns:`, `Raises:`), obligatoires sur les méthodes publiques et les fonctions de plus de 3 paramètres ; appliquées au code d'E4 et aux étapes suivantes ; E0 à E3 rattrapées plus tard par Benj. À noter dans `Contexte_technique_et_conventions.md`.
- **Choix 2** (journalisation de `ChoixCommune` et des erreurs) : Validé.
- **Choix 12** (date UTC) : Validé, avec la règle : tout horodatage affiché dans l'interface est converti dans le fuseau du navigateur (heure belge).
- **Point ouvert 1 (`</question>`)** : option A validée (`<` et `>` remplacés par `‹` et `›`), plus un nettoyage de la question à la réception : module `agent/question.py`, 6 étapes validées (entités HTML décodées, balises retirées, caractères invisibles retirés, NFC, espaces réduits, `<` `>` remplacés), contrôles de vide et de longueur sur le texte nettoyé.
- **Avertissement PyCharm** sur `raise ErreurAgent(e.code, …)` : faux positif (PyCharm élargit le `Literal` en `str`), `# noinspection PyTypeChecker` commenté, ajouté par Benj.
- **Choix 3** : Validé. Ajouter un commentaire sur le contrôle de la ligne `raise _Interruption("sortie_invalide")` du dernier tour (défensif : empêche une boucle infinie si l'interdiction des outils n'est pas respectée).
- **`_appeler` et `_boucle`** : docstrings explicatives à ajouter (fonctions centrales, à présenter au jury) ; le docstring de `_boucle` définit le **tour** : un tour = un appel au LLM, qui peut demander plusieurs outils à la fois ; tous sont exécutés et comptent pour un seul tour. Pas de changement dans `Conception_technique.md`.
- **Choix 11** (`max_tokens` = 16 000) : à confirmer avec les vrais appels d'E5.
- **À surveiller en E6** : nombre d'appels d'outils par tour (les résultats font grossir les jetons d'entrée) ; maximum par tour à ajouter si besoin.
- **`_traiter`** : relu, Validé.
- **Choix 4 modifié** (Validé) : si la première réponse a des affirmations vérifiées et que la correction change de type (refus, aide à reformuler), les survivants de la première réponse sont gardés ; condition dans `_citee`, avec un test.
- **Choix 5 et 8** : Validés.
- **`essai`** de `_verifier` annoté `Literal[1, 2]` (fin de l'expression conditionnelle de la ligne 476) ; docstring sur `_extrait_du_prompt` qui explique les suites de 8 mots.
- **À surveiller en E5** : seuil de 8 mots si le vrai prompt contient des exemples en français (faux retraits possibles).
- **À juger en E6** : points cités sans avoir été récupérés par un outil (`cites_sans_recuperation`).
- **Choix 7** : Validé, avec un repli corrigé : les **8 matières les plus fréquentes** de la commune (et non les 8 premières par ordre alphabétique) ; docstring de `_aide` qui dit qu'elle applique le principe « jamais d'invention » aux thèmes proposés.
- **Fait pendant la relecture** : docstring et commentaires de `_aide` ; repli sur les matières les plus fréquentes (`corpus.matieres_par_frequence`, 2 tests) ; gabarit `REFUS_OPINION` reformulé (« Je peux chercher ce que le conseil a décidé sur « {sujet} » ») pour ne pas promettre des décisions sur un sujet non vérifié (à revoir pendant les tests manuels).
- **Choix 6 et 9** : Validés.
- **Identifiants en français** (remarque de Benj, priorité basse, non bloquant) : écart par rapport à `Contexte_technique_et_conventions.md` (code en anglais). Si le temps le permet après la V0 : renommer les identifiants internes en anglais ; les champs et valeurs qui sortent du code (API, journal, corpus JSONL) sont une décision à part (migration ou réingestion). D'ici là, le nouveau code suit le style existant. Même chantier : retirer les abréviations (`ech`, `res`, `r`…), règle ajoutée à `~/.ai-context/profile.md` le 3 déc. 2026.
- **`outils.py`** : relu par Benj, Validé. Fait pendant la relecture : docstrings sur les formes de résultat (`ResultatExecution`, `_passage`, `_erreur`, constructeur d'`Outils`).
- **Choix 10 modifié** (Validé) : `coverage()` liste toujours toutes les communes couvertes, mais ne donne que les matières **des communes choisies**, par fréquence (`subjects` = `{commune: [matières]}`, `Corpus.matieres_par_commune`) ; 2 tests ajoutés, 1 test adapté.
- **`client.py` et `faux_client.py`** : relus. **Choix 1** (seam à nous) : Validé. Fait pendant la relecture : docstrings et commentaires des types de `client.py`.
- **À faire en E5** : sous-classe d'`ErreurClientLLM` pour la limite de dépense de la Console (HTTP 400) traduite en `plafond_atteint` ; comparer `ReponseClient.modele` au modèle configuré et journaliser une alerte s'ils diffèrent (Validé).
- **`reponses.py`** : relu, Validé. À ajouter avec le correctif du journal : code `erreur_interne` et son message générique. **Limite à énoncer devant le jury** : la vérification garantit que chaque passage cité existe mot pour mot, pas que l'affirmation du LLM le résume fidèlement (passage affiché sous chaque affirmation ; fidélité mesurée en E6).
- **`trace.py`** : relu, Validé. Fait pendant la relecture : totaux en `@computed_field` (présents dans le JSON, 1 test), `erreur` / `type_reponse` / `motif` typés en `Literal`. **À faire en E6** : la `Trace` écrite sur disque exclut `EtapeOutil.arguments` (requête dérivée de la question) et `SourceRetiree.passage` (`Conception_technique.md:130`).
- **`couts.py`** : relu, Validé. Fait : `JournalInvalide` (ligne illisible = démarrage refusé, avec le numéro de ligne), `issue` / `motif` typés. Limites connues : deux processus simultanés ne partagent pas le total ; seuil de 100 000 jetons de Haiku 5.5 à vérifier en E6.

## Bilan (3 déc. 2026)

Relecture terminée avec Benj ; toutes les corrections décidées sont dans un commit séparé (201 tests verts, mypy et ruff sans erreur). Ce qui reste est reporté dans les fiches E5, E6 et E7 de `Plan_implementation.md`.
