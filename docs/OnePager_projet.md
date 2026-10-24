# Séance publique

*Pose une question sur les décisions de tes institutions et obtiens la réponse avec la source officielle.*

**Destinataire** : Simon, coordinateur de la formation · **Porteur** : Benjamin Lemin · **Version** : brouillon du 23 octobre 2026

## Le sujet

Les décisions des institutions publiques (travaux, organisation des écoles, budgets) sont accessibles à tous, mais noyées dans des procès-verbaux de dizaines de pages. 
Un citoyen qui veut simplement savoir « que s'est-il décidé dans ma commune ? » n'a ni le temps ni les repères pour les lire, et le jargon administratif n'arrange rien. 
**Mission : simplifier l'accès aux décisions des différents gouvernements du pays**, de la commune au fédéral.

## L'application métier

**Séance publique est un chatbot qui rend accessibles les décisions politiques du pays.** 
Le citoyen pose sa question en langage courant et reçoit une **réponse courte, accompagnée des passages exacts des documents officiels** (institution, séance, date, page). 
Si l'information n'est pas dans les documents, l'outil **refuse de répondre** plutôt que d'inventer, et indique quel autre niveau de pouvoir est compétent.

Fonctionnalités envisagées :
- **Explorer** : voir les thèmes traités par une institution, à partir d'une liste fixe de thèmes.
- **Suivre** : retrouver les dernières décisions sur un sujet donné.
- **Comprendre** : repérer le vocabulaire officiel et l'expliquer en langage courant.
- **Vérifier** : consulter à tout moment le passage officiel qui fonde la réponse.
- **S'orienter** : savoir quel niveau de pouvoir décide de quoi.
- **Connaître la couverture** : voir quelles institutions et quelles périodes sont disponibles.

Cadrage :
- **Public** : tout citoyen, sans présupposé sur son niveau de connaissance des institutions.
- **Sources** : les documents officiels publiés par les institutions (ordres du jour, procès-verbaux, décisions), à tous les niveaux de pouvoir.
- **Principes** : neutralité, citations vérifiables, refus explicite en cas d'absence de source. L'outil informe ; il n'analyse pas les tendances politiques.

## Technologies envisagées

- **Python** : environnement virtuel, Pydantic, Git
- **Extraction et découpage** de documents PDF
- **ChromaDB** : base vectorielle, avec métadonnées (institution, date, thème)
- **API d'un LLM** : sorties JSON structurées (étiquetage par thème, réponses)
- **Agent et outils** : thèmes, décisions, recherche, glossaire ; serveur MCP possible
- **FastAPI** : API REST
- **HTML, CSS et JavaScript** : interface web simple
- **Docker** : conteneurisation
- **Jeu de test de référence** : 20 à 30 questions
- **Claude Code** : développement assisté par IA

## Alignement avec le Masterbadge

Le projet couvre le cœur de la partie obligatoire :
- **chaîne RAG avec citation des sources** (préparation des documents, base vectorielle) ;
- **sorties structurées, appel d'outils par un agent et suivi du coût en tokens** ;
- **jeu de test de référence et détection des hallucinations** ;
- **sécurité** (injection de prompt présente dans les documents, données personnelles, biais) ;
- **déploiement** (API REST, Docker, suivi des appels).

Il répond à un besoin métier réel : neutralité, citations vérifiables et refus explicite en cas d'absence de source.
