# Évaluation : format du jeu de test et script

Type: grilling
Status: open
Blocked by: 06, 08

## Question

Format d'un cas de test (question, type de réponse attendu, points de référence, passages attendus), ce que le script mesure automatiquement (citations vérifiées, refus, rappel des points, coût, temps) et ce qui reste jugé à la main ; LLM juge ou non ; coût d'une campagne dans le budget.

Contexte apporté par « Vérification des citations mot pour mot » : mesures automatiques retenues : (a) taux de sources vérifiées au 1er essai, (b) taux après l'essai correctif, (c) affirmations retirées par question ; passages de moins de 5 mots et points cités sans avoir été récupérés comptés comme signaux. Le soutien du passage à l'affirmation est jugé à la main par Benj ; juge LLM à trancher ici.

Contexte apporté par « Agent et ses 4 outils minces » : le script appelle `Agent.repondre(question)`, qui renvoie la réponse et une `Trace` (outils appelés, tokens, coût, durée, bilan de vérification, modèle) : c'est la source des mesures automatiques. Faux client LLM scripté disponible pour les tests sans crédit ; le modèle est un paramètre de l'agent (comparaison des modèles).
