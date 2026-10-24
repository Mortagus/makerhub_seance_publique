# Grille d'évaluation : compétences du Masterbadge et projet Séance publique

> Source : `Masterbadge Hardskills Dev IA.pdf` (37 objectifs obligatoires, niveaux de Bloom indiqués). Cette grille sert à vérifier que le projet **met en évidence** les acquis de la formation, et à arbitrer le périmètre de la V0/V1 : une fonctionnalité qui ne démontre aucun objectif est candidate à la coupe. Mise à jour le 24 octobre 2026.
>
> Légende « Preuve » : ce qu'on pourra montrer au jury. « Version » : V0, V1, V2 selon `Cadrage_V0.md`.

## 1. Partie obligatoire

### Fondamentaux de l'IA générative et des LLM

| Objectif | Bloom | Où le démontrer | Preuve | Version |
|---|---|---|---|---|
| Définir token, fenêtre de contexte, température, embedding | 1 | Présentation orale ; choix de température documenté | Section « choix techniques » de la présentation | Oral |
| Expliquer le fonctionnement d'un LLM | 2 | Présentation orale | Idem | Oral |
| Décrire les principaux modèles du marché (coût, performance, confidentialité) | 2 | Choix du modèle (génération vs étiquetage) justifié | Courte note de choix de modèle avec comparaison de coûts | V1 |
| Reconnaître les cas d'usage pertinents d'un LLM | 2 | Justification du RAG + refus plutôt que LLM seul | Présentation (limites du chatbot) | Oral |

### Python pour le développement IA

| Objectif | Bloom | Où le démontrer | Preuve | Version |
|---|---|---|---|---|
| Structurer un projet Python (venv, dépendances, variables d'environnement) | 3 | Structure du dépôt, `.env` non versionné | `pyproject.toml`/requirements, `.env.example` | V0 |
| Valider des données avec typage, dataclasses, Pydantic | 3 | Modèles pour chunks, métadonnées, réponses | Modèles Pydantic | V0 |
| Versionner avec Git | 3 | Historique de commits propre | `git log` | V0 |

### Intégration de LLM via API

| Objectif | Bloom | Où le démontrer | Preuve | Version |
|---|---|---|---|---|
| Décrire la structure d'une requête/réponse d'API LLM | 2 | Oral, appui sur un appel réel | Exemple commenté | Oral |
| Appeler un LLM via API et SDK | 3 | Génération de la réponse | Code | V0 |
| Produire des sorties structurées conformes à un schéma JSON | 3 | Étiquetage par thème à l'ingestion ; réponse structurée (réponse, citations, refus) | Schéma + validation Pydantic | V0 (réponse), V1 (étiquetage) |
| Calculer tokens et coût d'un traitement | 3 | Coût d'ingestion et par question | Rapport de coût | V1 |

### Prompt engineering

| Objectif | Bloom | Où le démontrer | Preuve | Version |
|---|---|---|---|---|
| Citer les techniques (zero-shot, few-shot, CoT) | 1 | Oral ; few-shot dans l'étiquetage | Prompts versionnés | V1 |
| Rédiger prompt système et instructions | 3 | Prompt de réponse (citations, refus, neutralité) | Prompts dans le dépôt | V0 |
| Repérer une réponse incorrecte ou une hallucination | 2 | Évaluation sur le jeu de test | Analyse des échecs | V0 |

### Embeddings, bases vectorielles, RAG

| Objectif | Bloom | Où le démontrer | Preuve | Version |
|---|---|---|---|---|
| Expliquer embeddings et recherche sémantique | 2 | Oral | Présentation | Oral |
| Préparer des documents (extraction, nettoyage, découpage) | 3 | Découpage par point d'ordre du jour | Pipeline d'ingestion | V0 |
| Mettre en œuvre une base vectorielle | 3 | ChromaDB avec métadonnées | Code | V0 |
| Chaîne RAG simple avec citation des sources | 3 | Cœur du projet | Démo + jeu de test | V0 |

### Tool use, agents, MCP

| Objectif | Bloom | Où le démontrer | Preuve | Version |
|---|---|---|---|---|
| Décrire l'appel d'outils | 2 | Oral appuyé sur l'agent | Présentation | V1 |
| Expliquer le rôle de MCP (clients, serveurs, outils, ressources) | 2 | Oral | Présentation | V1/V2 |
| **Développer un serveur MCP simple exposant un outil** | 3 | Exposer l'outil de recherche | Serveur MCP minimal | **À arbitrer, voir §3** |
| Mettre en œuvre un agent utilisant un ou deux outils | 3 | Agent avec outils « thèmes » et « recherche/décisions » | Code + traces | V1 |

### Évaluation et tests

| Objectif | Bloom | Où le démontrer | Preuve | Version |
|---|---|---|---|---|
| Expliquer les limites des tests classiques pour une app LLM | 2 | Oral | Présentation | Oral |
| Constituer un jeu de tests de référence | 3 | 20 à 30 questions vérifiées à la main (dont refus, chronologie, injection) | Fichier de jeu de test + script d'évaluation | V0 |

### Sécurité

| Objectif | Bloom | Où le démontrer | Preuve | Version |
|---|---|---|---|---|
| Citer les risques du Top 10 OWASP LLM | 1 | Note de sécurité | Document | V1 |
| Protéger secrets et données personnelles | 3 | `.env`, gestion des noms de personnes dans les PV | Note + code | V1 |
| Expliquer la prompt injection et ses risques | 2 | Document piégé dans le corpus de test | Cas dans le jeu de test | V1 |

### Déploiement et exploitation

| Objectif | Bloom | Où le démontrer | Preuve | Version |
|---|---|---|---|---|
| API REST (FastAPI) | 3 | Endpoints de question, thèmes, couverture | Code | V1 |
| Conteneuriser avec Docker | 3 | Dockerfile + compose | Build reproductible | V1 |
| Suivre les appels LLM et leurs coûts | 3 | Journal des appels (tokens, coût, latence) | Log / table | V1 |

### Développement assisté par IA

| Objectif | Bloom | Où le démontrer | Preuve | Version |
|---|---|---|---|---|
| Utiliser un assistant de code sur un projet réel | 3 | Tout le projet | Historique | V0 |
| Rédiger des instructions de projet | 3 | `CLAUDE.md` + cadrage avant code | `CLAUDE.md`, `docs/` | Fait (à maintenir) |
| Relire et tester le code généré | 3 | Revue + tests | Journal de relecture (ce qui a été corrigé) | V0 |

### Cadre légal et éthique

| Objectif | Bloom | Où le démontrer | Preuve | Version |
|---|---|---|---|---|
| Citer les obligations AI Act et RGPD du développeur | 1 | Note éthique/légale | Document | V1 |
| Expliquer biais et risques | 2 | Même note + neutralité du prompt | Document | V1 |

### Projet de synthèse

| Objectif | Bloom | Où le démontrer | Preuve | Version |
|---|---|---|---|---|
| Présenter son application et ses choix techniques | 3 | Présentation finale | Slides / démo | Fin |
| **Développer une application IA répondant à un besoin métier** | **6** | Le projet entier | Application fonctionnelle | V0 à V1 |

## 2. Partie optionnelle : ce que le projet touche déjà

Rien d'obligatoire. Deux objectifs sont couverts « gratuitement » : **rédiger la note de cadrage** (les documents de `docs/`) et **présenter une démonstration et ses limites**. Les autres (Streamlit/Gradio, local, LangChain, cloud, low-code…) ne sont pas visés : l'interface HTML/FastAPI est un choix assumé qui ne rapporte rien côté optionnel, et ce n'est pas un problème.

## 3. Lecture : conséquences pour le périmètre

1. **Contradiction à lever : le serveur MCP.** `Cadrage_V0.md` le classe « retirable si retard », alors que « développer un serveur MCP simple exposant un outil » est un objectif **obligatoire** de niveau 3. Recommandation : le garder, mais en version minimale (un seul outil, la recherche citée, réutilisant la fonction déjà écrite pour l'agent). C'est quelques heures, pas un chantier. Ce qui reste retirable : tout le reste de la V2.
2. **Fonctionnalités qui ne démontrent aucun objectif** : « S'orienter » et la **deuxième commune** n'apparaissent dans aucune ligne de la grille. Ce sont les premières à couper (déjà « si le temps le permet »). Le **glossaire** et la **couverture** non plus ne sont pas indispensables à la grille : garder la version la plus simple (liste de termes en JSON injectée au prompt, registre en un fichier).
3. **Ce qui est indispensable à la grille et peu visible dans le cadrage actuel** :
   - suivi des tokens et du coût (V1, peu de travail, mais à prévoir dès le premier appel : le journaliser dès la V0 coûte moins cher que de le rajouter) ;
   - une **note sécurité/éthique/légale** unique (OWASP, prompt injection, RGPD, AI Act, biais) : ~5 objectifs de niveau 1-2 couverts par un seul document ;
   - un **journal de relecture** du code généré (objectif « relire et tester ») : à tenir au fil de l'eau, impossible à reconstituer après coup ;
   - un cas de **prompt injection** et un cas de **donnée personnelle** dans le jeu de test.
4. **Le jeu de tests est le pivot** : il porte hallucination, refus, golden dataset, injection. Aujourd'hui : 6 candidats pour Hélécine, non vérifiés (commune remplacée par Hannut le 24 oct. 2026, voir `Suivi_selection_source.md` §6 : les candidats sont à refaire ou à adapter). C'est le meilleur travail à faire en dehors des 6 jours.
5. **Niveau 6 (Créer)** : le seul objectif de ce niveau est « application répondant à un besoin métier ». Le jury évaluera donc surtout un produit cohérent et fonctionnel de bout en bout ; mieux vaut un périmètre étroit qui marche (une commune, refus fiable) qu'un périmètre large partiel.
