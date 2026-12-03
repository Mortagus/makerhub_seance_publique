# Relecture d'E5 — Agent réel et ligne de commande

Préparée le 3 déc. 2026. Commits `e0ccc23` (E5) et `c266fc2` (préchauffage). Environ 560 lignes de code et 290 de tests. Priorité (règles du plan et calendrier révisé) : l'adaptateur et le prompt système, ce que le jury fera expliquer.

## Déjà tranché par Benj (3 déc. 2026, pendant l'étape)

- Consigne adresse et date de naissance dans le prompt dès E5.
- Ordre de travail : adaptateur et commande testés sans crédit, prompt relu avant tout appel payant.
- Prompt : consigne « Projet de décision », cache automatique, réflexion au défaut de Haiku 5.5 (`medium`), `sujet` nul hors `opinion`, `non_couvert` réservé aux questions qui **nomment** une commune, une institution ou une période non couverte.
- Chargement du modèle d'encodage au démarrage (`Recherche.prechauffer()`), `HF_HUB_OFFLINE` documenté.

## Ordre de lecture

### 1. `src/seance_publique/agent/client_anthropic.py` (le cœur d'E5)

- `creer` : un appel, et la traduction des erreurs du SDK en erreurs de l'agent.
- `parametres` : `RequeteLLM` → arguments de `messages.create` (public pour les tests).
- `_reponse` : `Message` du SDK → `ReponseClient` ; `brut` garde les blocs tels quels.
- `format_api` : le schéma Pydantic de la réponse finale, réduit au sous-ensemble accepté par l'API.
- `_message` : nos 3 types de messages → format de l'API.
- Python : `match m: case MessageUtilisateur(texte=texte):` est du *pattern matching* qui déstructure un dataclass (lit l'attribut et le lie à une variable, en une ligne).

### 2. `src/seance_publique/agent/prompt.py`

Déjà relu sur le fond ; à relire pour la forme, en entier. Les nombres viennent des constantes du code (f-string) ; `{{problemes}}` dans `MESSAGE_CORRECTION` est un `{problemes}` littéral, rempli plus tard par `.format()`.

### 3. `src/seance_publique/agent/client.py` et `agent.py` (6 lignes)

`LimiteFournisseurAtteinte` et sa traduction en `plafond_atteint` dans `Agent._appeler`.

### 4. `src/seance_publique/cli.py`, `reglages.py`, `affichage.py`

`construire_agent` (tout le câblage), `demander`, les réglages `pydantic-settings`, le rendu texte.

### 5. `src/seance_publique/recherche/index.py`

`prechauffer` (une vraie recherche au démarrage).

### 6. Tests : `tests/test_client_anthropic.py`

Un faux SDK (`_SDK`, `_Messages`) remplace `anthropic.Anthropic` : vrais objets `Message` du SDK construits par `model_validate`, vraies classes d'erreur du SDK.

## Choix faits seul (à valider)

1. **Où vit la limite du fournisseur** : `LimiteFournisseurAtteinte` est dans `agent/client.py` (le *seam*), pas dans l'adaptateur, pour que l'agent n'importe jamais le SDK. Détection par le texte du message (« usage limits ») : le SDK n'a pas de classe dédiée, c'est le seul signal.
2. **Toutes les autres erreurs = `llm_indisponible`** : y compris un 400 de notre fait (schéma refusé) et un 401 (clé invalide), avec le message « Réessayez dans quelques minutes ». La vraie cause est dans le journal (`logging`, avec le `request_id`). Alternative : un code `configuration_invalide` pour 400 et 401, message « le service est mal configuré ».
3. **Délai et reprises du SDK par défaut** : 2 reprises automatiques, délai de **10 minutes** par appel ; au pire environ 30 min avant `llm_indisponible`. Alternative : un délai de 60 s (nos appels durent 2 à 20 s).
4. **Schéma final** (`format_api`) : `$ref` remplacés par leur définition, `discriminator` retiré, puis `anthropic.transform_schema` (helper public du SDK). Les schémas des **outils** partent tels quels (pas de `strict`, donc `minLength`/`maxLength` acceptés) ; Pydantic revalide les arguments de toute façon.
5. **Alerte de modèle** : dans l'adaptateur (qui connaît le modèle envoyé), une seule fois par processus ; la `Trace` garde le modèle configuré.
6. **Pas de streaming** : `max_tokens` = 16 000, sous le seuil où le SDK exige le streaming.
7. **Réglages** : clé facultative (`SecretStr`, absente de `repr()` et des journaux) ; `.env` et `config/tarifs.toml` lus **depuis le dossier courant** (lancer depuis la racine du dépôt, comme `data/`).
8. **`--json`** sur `demander` (pas demandé par le plan) : réponse et `Trace` complètes en JSON, utile pour déboguer E6.
9. **Coulisses à l'écran** : le rendu texte montre les arguments des outils (requêtes dérivées de la question). Rien n'est écrit sur disque ; la règle « pas d'arguments dans la `Trace` persistée » reste pour E6.
10. **`construire_agent` dans `cli.py`** : partagé par `demander`, puis `evaluer` (E6) ; à déplacer dans un module à part en E7 si l'API en a besoin.
11. **`MAX_TOURS_OUTILS` déplacé dans `outils.py`** : le prompt en a besoin et `agent.py` importe le prompt (import circulaire sinon).
12. **Préchauffage dans `construire_agent`** : la question sans commune (`ChoixCommune`, sans LLM) attend aussi le chargement du modèle en ligne de commande. Sans effet dans l'API (chargé une fois).

## Points ouverts et limites (pas à trancher maintenant)

- **À juger en E6** : passage trop court pour l'affirmation (« soit un total de 30 périodes. ») ; statut mal rendu (« invité à approuver » sur une Décision) ; 7 entrées sur environ 29 points « écoles ».
- **Parenthèses doublées** dans le gabarit `rien_de_pertinent` (E4) : « (conseil communal de Hannut (11 séances, …)) ».
- **Avertissement Hugging Face** à chaque lancement sans `HF_HUB_OFFLINE=1` ; réglage du conteneur en E11.

## Décisions de la relecture

- **`creer` validé** (3 déc. 2026).
- **Choix 2 modifié** : nouveau code `configuration_invalide` (sous-classe `ConfigurationInvalide` dans `agent/client.py`) pour 400 (hors limite de la Console), 401, 403 et 404 ; message « Le service est mal configuré… réessayer ne servira à rien tant qu'il n'est pas corrigé. » ; à traduire en HTTP 503 par l'API (E7).
- **Choix 3 modifié** : délai de 60 s par tentative (`DELAI_APPEL_S`), reprises du SDK gardées (2), soit environ 3 min au pire.
- **Avertissements de PyCharm corrigés** : `isinstance(b, TextBlock)` / `ToolUseBlock` au lieu de `b.type == "…"` (PyCharm ne suit pas l'union discriminée, mypy si) ; `format_api` prend un `Mapping[str, Any]`, sans `assert` (l'affinage du type se perdait dans la *closure* `inliner`).
- **Hors relecture, noté par Benj** : schémas (cas d'utilisation, architecture) pour la présentation et pour Benj, après la V0.
- **`parametres` et `_reponse` validés**, choix 4 (schémas des outils tels quels), 5 (alerte de modèle une fois par processus) et 6 (pas de streaming) validés (3 déc. 2026).
- **`format_api` et `_message` validés** (3 déc. 2026).
- **Prompt validé pour la forme** (3 déc. 2026) ; « Prefer the sentence that states the decision » à rejuger sur les chiffres d'E6.
- **`prechauffer` (choix 12) et les tests validés** (3 déc. 2026). **Relecture d'E5 terminée.**
- **`cli.py`, `reglages.py`, `affichage.py` validés**, choix 7 à 10 validés (3 déc. 2026). Avertissement de PyCharm corrigé dans `texte_trace` : la propriété calculée `trace.cout_usd` est lue une fois dans une variable locale avant le test `is None`.
