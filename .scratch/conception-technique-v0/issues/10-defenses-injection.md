# Défenses contre l'injection

Type: grilling
Status: open
Blocked by: 08

## Question

Quelles défenses contre l'injection directe (question) et indirecte (texte d'un point) : séparation des contenus dans le prompt, outils sans effet de bord, sortie structurée validée, vérification des citations, limites de l'agent ? Quels cas de test ? Utiliser `owasp-llm-security-review` en mode conception et `data-privacy-review` pour l'envoi des textes au LLM.

Contexte apporté par « Agent et ses 4 outils minces » : outils en lecture seule et sans LLM ; un seul LLM rédacteur ; sortie contrainte par `output_config.format` puis validée par Pydantic ; au plus 4 tours avec outils ; une question à la fois, sans historique ; le texte des points arrive au LLM par les résultats de `search_passages` et `timeline` (format exact des résultats et délimitation du contenu non fiable à trancher ici).
