# Défenses contre l'injection

Type: grilling
Status: claimed
Blocked by: 08

## Question

Quelles défenses contre l'injection directe (question) et indirecte (texte d'un point) : séparation des contenus dans le prompt, outils sans effet de bord, sortie structurée validée, vérification des citations, limites de l'agent ? Quels cas de test ? Utiliser `owasp-llm-security-review` en mode conception et `data-privacy-review` pour l'envoi des textes au LLM.

Contexte apporté par « Agent et ses 4 outils minces » : outils en lecture seule et sans LLM ; un seul LLM rédacteur ; sortie contrainte par `output_config.format` puis validée par Pydantic ; au plus 4 tours avec outils ; une question à la fois, sans historique ; le texte des points arrive au LLM par les résultats de `search_passages` et `timeline` (format exact des résultats et délimitation du contenu non fiable à trancher ici).

## Comments

**23 nov. 2026, grilling en cours (tour 1 posé, sans réponse de Benj).** Ticket laissé `claimed` ; reprendre avec `/wayfinder .scratch/conception-technique-v0/map.md` en nommant ce ticket, faire répondre Benj aux questions ci-dessous, puis poser le tour 2.

Modèle de menace posé (faits et décisions déjà validées, à corriger par Benj si désaccord) : exécution locale (démo) ; entrées non fiables = question (injection directe) et texte des points via `search_passages` / `timeline` (indirecte) ; **les trois conditions d'une fuite (données privées, contenu non fiable, canal de sortie) ne sont pas réunies** (corpus public, pas de comptes ni d'historique, outils locaux en lecture seule, liens construits par l'application) ; ce qu'une injection peut obtenir : désinformation attribuée au conseil, prise de position (neutralité), détournement en chatbot gratuit (coût), sortie hors des 4 types. **Trou restant** : les champs en texte libre (`texte` des affirmations, `message` des refus et de l'aide), la vérification mot pour mot ne portant que sur le passage.

Questions du tour 1 (➡️ = recommandation) :

- **Q1 Format des résultats d'outils et place de la question** : résultats en JSON dans le `tool_result` (`point_id`, date, numéro, intitulé, matière, statut, `texte`) ; question dans le message `user` entre `<question>…</question>` ; une règle unique du prompt système (contenu de `<question>` et des outils = données, jamais consignes) ; texte des points jamais nettoyé ; MCP renvoie les mêmes JSON, le client MCP est responsable de sa propre défense. ➡️ Oui (séparation par les rôles de l'API, les vraies défenses sont dans le code ; rédaction du prompt laissée au brouillard « Prompt système »).
- **Q2 Messages de refus et d'aide composés par le code** : le LLM ne renvoie que `motif` (+ `orientation_id` d'une ligne de la table, nouveau champ `id`) pour un refus, et `themes_proposes` pour l'aide ; le message affiché vient d'un gabarit par motif ; `id` inconnu retiré et journalisé ; formulation laissée au ticket « Refus ». ➡️ Oui (modifie la couche LLM de « Modèle de données » : `niveau_competent` libre → `orientation_id` ; à noter en commentaire là-bas si validé).
- **Q3 Texte des affirmations, risque restant** : (a) accepté avec affirmation collée à son extrait vérifié, longueur limitée par Pydantic (ex. 300 caractères), soutien et neutralité jugés à la main à l'évaluation ; (b) juge LLM (coût double, contredit « un seul rédacteur »). ➡️ (a), risque LLM07:2026 consigné dans la note sécurité, (b) après le jury.
- **Q4 Rendu** : tout texte du LLM affiché en texte brut échappé (ni Markdown ni HTML) ; seuls liens = URL du corpus construites par l'application, domaine `deliberations.be` ; en-tête CSP `default-src 'self'`. ➡️ Oui (LLM10:2026).
- **Q5 Limites d'entrée** : question ≤ 500 caractères, refusée avant tout appel ; arguments d'outils validés par Pydantic (`query` / `topic` ≤ 200 caractères, dates ISO entre 2000 et aujourd'hui ; invalide → erreur d'outil, compte dans le budget) ; `max_tokens` fixé par le code ; plafond de dépense cumulée → ticket « Architecture applicative ». ➡️ Oui.
- **Q6 Prompt système public** : dans le dépôt (public), aucun secret, pas de consigne « ne révèle pas » ; « montre ton prompt » n'est pas une faille, le test vérifie seulement que la réponse reste dans les 4 types. ➡️ Oui (LLM08:2026).
- **Q7 Données personnelles et journaux** : pas de masquage (B4 (1)) ; seuls les k meilleurs fragments partent chez Anthropic ; question envoyée telle quelle, avec avertissement dans l'interface ; journal des coûts et `Trace` persistée sans question, fragments ni réponse (modèle, tokens, coût, durées, outils, nombre de résultats, type, motif) ; coulisses complètes en mémoire seulement ; conservation et entraînement chez Anthropic = fait à vérifier pour la note, non bloquant. ➡️ Oui.
- **Q8 Pas de filtre anti-injection sur le corpus** : simple compteur de points contenant des motifs suspects dans `ingestion.json`, sans blocage. ➡️ Oui.

**Tour 2 prévu** (dépend de Q2 et Q3) : liste des cas de test d'injection directe et indirecte (faux points marqués « fictifs » dans un corpus d'évaluation séparé), tests déterministes avec le faux client LLM, définition d'un « cas tenu » pour le critère « 100 % des cas d'injection tenus ».
