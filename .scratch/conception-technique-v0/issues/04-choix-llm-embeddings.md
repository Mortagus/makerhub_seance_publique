# Choix du LLM et du modèle d'embeddings (faits)

Type: research
Status: resolved
Blocked by: 

## Question

Faits pour trancher : modèles Anthropic actuels (Haiku, Sonnet) : prix par million de tokens, qualité en français, sorties structurées, appel d'outils, cache de prompt, conditions de traitement des données ; estimation du coût d'une question et d'une campagne d'évaluation (30 questions) au regard d'un budget de 25 $. Embeddings (Anthropic n'en fournit pas) : modèles multilingues locaux adaptés au français (taille, RAM et VRAM, qualité), et options API (dont Voyage AI, recommandé par Anthropic) avec prix et compte nécessaire. Description courte des autres modèles du marché (coût, performance, confidentialité) pour la note de choix du modèle.

## Answer

Résolu le 19 nov. 2026 par un sous-agent de recherche. Note complète : `docs/research/choix-llm-embeddings.md` sur la branche locale `research/choix-llm-embeddings` (commit f7386c8, jamais fusionnée). Faits, pas décision : le choix se fait dans « Recherche : découpage pour l'index, sémantique ou hybride » et dans la note de choix du modèle.

- Prix (USD / M tokens) : Haiku 5.5 0,10 / 0,50 ; Sonnet 5.5 2 / 10 ; lecture du cache ÷10 ; Batch -50 %. La réflexion est facturée en sortie : désactivable sur Haiku 5.5, pas sur Sonnet 5.5.
- Sorties structurées stables (`json_schema`, `strict` sur les outils) ; `oneOf`, `min/max`, `minLength/maxLength` non pris en charge par le schéma.
- Estimation par campagne de 30 questions : Haiku de 0,05 à 0,2 $ ; Sonnet de 0,9 à 3,5 $ (environ 4,2 $ avec juge LLM). Hypothèses arbitraires (réflexion à 1000 tokens par appel), à confirmer par le journal des coûts.
- Embeddings locaux (MMTEB multilingue, Retrieval) : Qwen3-Embedding-0.6B 64,6 ; multilingual-e5-large-instruct 57,1 (512 tokens au maximum) ; bge-m3 54,6 (dense et creux). ⚠️ Classement français seul non vérifié. La RAM de WSL (7 Go) est le point serré ; ⚠️ GPU dans Docker non vérifié (peut demander `sudo`).
- Voyage par API : coût négligeable, mais pour refuser l'usage des données à l'entraînement il faut enregistrer un moyen de paiement.
- Autres fournisseurs décrits pour la note de choix du modèle : OpenAI, Google, Mistral. ⚠️ Qualité comparée non vérifiée.
