# Projet MakerHub — Idées complémentaires

> Rassemble toutes les idées : les miennes (sections A à C), les propositions de secours du centre (D) et tes idées de `Cours_23_10_2026.md` extrapolées (E). Étape actuelle : **diverger uniquement**. Pas de tri, pas de choix ici.

## Présélection (en cours)

| Statut | Idée | Note |
|---|---|---|
| Retenue | **A5 + E6** : recherche d'emploi partant de l'adresse et des critères du candidat (veille marché + recherche inversée d'entreprises) | Hypothèse de départ : la plupart des outils partent de l'offre, pas du candidat. **À vérifier** avant de s'engager (existe-t-il déjà un outil équivalent, en Belgique ou ailleurs ?) |

| **Choisie** (après échange avec le formateur) | **E5 + A1** : RAG citoyen avec citations sur des documents publics (institutions, journalistes). Suite dans `Brainstorm_app_citoyenne.md` | Ambitieux : le périmètre du MVP devra être strictement délimité (une institution, un type de document). Motivation : dimension sociétale |

*(à compléter au fil du filtrage)*

---

Contraintes rappelées : 6 jours, doit "parler" à Technobel, doit démontrer des compétences du Masterbadge Hardskills Dev IA (`prive/Masterbadge Hardskills Dev IA.pdf`, document de Technobel non versionné).

Légende compétences (abréviations du Masterbadge) :
**API** = intégration LLM / sorties JSON / coût tokens · **RAG** = embeddings, base vectorielle, citations · **AGENT** = function calling, agent, serveur MCP · **EVAL** = golden dataset · **SEC** = secrets, prompt injection, RGPD · **DEPLOY** = FastAPI, Docker, suivi des coûts · **PY** = projet Python, Pydantic, Git · **DAI** = dev assisté par IA (CLAUDE.md, relecture) · *(opt.)* = partie optionnelle

---

## A. Idées orientées Technobel (public : stagiaires, formateurs, administration)

### A1. Assistant « syllabus » pour stagiaires
- **Problème** : les stagiaires posent toujours les mêmes questions (planning, règles, contenu des cours, modalités d'évaluation).
- **Idée** : chatbot RAG sur les documents de formation, qui répond **en citant ses sources**.
- **Compétences** : RAG, API, SEC (données perso), DEPLOY, EVAL
- **Faisabilité 6 j** : bonne, c'est le cas d'école. Risque : projet très "classique", peu différenciant.

### A2. Cartographe de compétences (Masterbadge ↔ projets / cours)
- **Problème** : difficile de voir quelles compétences d'un référentiel sont réellement couvertes par un stagiaire.
- **Idée** : on fournit un référentiel (comme ce PDF) + des preuves (code, rapports) ; le LLM propose un mapping avec **sortie JSON structurée** et un niveau de Bloom estimé, avec justification.
- **Compétences** : API (JSON schema), PY (Pydantic), EVAL, DEPLOY
- **Faisabilité** : bonne. Très "meta" et parle directement à Technobel. Risque : évaluer la qualité du mapping.

### A3. Générateur d'exercices et de quiz pour formateurs
- **Problème** : créer des exercices variés, calibrés par niveau de Bloom, prend du temps.
- **Idée** : le formateur donne un objectif pédagogique, l'outil génère exercices + correction + grille d'évaluation (JSON validé).
- **Compétences** : API, prompt engineering, PY, EVAL (vérifier les hallucinations), Streamlit/Gradio *(opt.)*
- **Faisabilité** : très bonne. Risque : la valeur dépend de la qualité des prompts, pas de l'architecture.

### A4. Serveur MCP « Technobel »
- **Problème** : les outils IA (Claude Code, etc.) ne connaissent pas les ressources internes.
- **Idée** : un serveur MCP exposant 1-2 outils (ex. `chercher_formation`, `lister_competences_masterbadge`) utilisables depuis un assistant.
- **Compétences** : AGENT (MCP + function calling), PY, DAI, SEC
- **Faisabilité** : bonne mais **étroite**, à combiner avec une autre idée (A1 ou A2) plutôt que seule.

### A5. Aide à la veille emploi / marché IT pour la Belgique
- **Problème** : les stagiaires ne savent pas quelles compétences le marché local demande.
- **Idée** : agrégation d'offres (sources publiques) → extraction structurée de compétences → comparaison avec le contenu des formations.
- **Compétences** : API (extraction JSON), PY, DEPLOY, SEC (respect des CGU / RGPD)
- **Faisabilité** : moyenne (le scraping est un risque de temps). Lien avec ton idée « outil de recherche d'entreprises ».

### A6. Triage de tickets / demandes de support interne
- **Problème** : demandes diverses (matériel, accès, pédagogie) à orienter vers la bonne personne.
- **Idée** : classification + extraction de champs + brouillon de réponse, avec un humain qui valide.
- **Compétences** : API, EVAL (golden dataset de tickets), SEC (données perso), AGENT
- **Faisabilité** : bonne. Risque : données réelles indisponibles, il faut créer un jeu synthétique.

### A7. Générateur de flashcards pédagogiques *(idée de Benj)*
- **Problème** : un étudiant a des notes de cours ou des PDF et doit mémoriser des définitions et des points théoriques précis.
- **Fonctionnalité type** (extrapolée) : on dépose un support de cours ; l'outil le découpe, génère des **cartes question/réponse en JSON validé** (question, réponse, **extrait source avec page**, niveau de Bloom, difficulté) et propose un mode révision avec répétition espacée. Export possible vers un format réutilisable (CSV, Anki).
- **Compétences** : API (JSON schema), PY (Pydantic), RAG (préparation des documents : extraction, nettoyage, découpage), EVAL (une carte doit être vérifiable dans la source, donc détection d'hallucinations), DEPLOY, Streamlit/Gradio *(opt.)*
- **Faisabilité 6 j** : très bonne. Périmètre naturellement limité, résultat facile à démontrer.
- **Risque** : le marché est saturé (Anki, Quizlet et d'autres ont déjà des générateurs IA). Il faudrait se différencier : **cartes toujours liées à leur source**, niveau de Bloom, contrôle qualité automatique.
- **Lien Technobel** : fort. Utilisable avec les supports de formation et le référentiel Masterbadge, et utile pour ton propre apprentissage.

## B. Idées « outil pour développeurs » (cohérentes avec ton profil PHP/Symfony/Drupal)

### B1. Assistant de relecture / migration PHP → Python
- **Idée** : analyse un fichier ou module PHP (Symfony), explique son comportement et propose un équivalent Python idiomatique, avec tests générés.
- **Compétences** : API, EVAL (golden dataset de snippets), DAI, PY
- **Faisabilité** : bonne. Se prête à une démo concrète, et sert aussi ton apprentissage.

### B2. Banc d'essai de prompts (« prompt lab ») avec suivi des coûts
- **Idée** : on teste un même prompt sur plusieurs modèles, on compare qualité, latence et **coût en tokens** sur un golden dataset.
- **Compétences** : API (multi-fournisseurs), EVAL, DEPLOY (suivi des appels et coûts), PY
- **Faisabilité** : très bonne. Couvre beaucoup d'objectifs mesurables, public = développeurs.

### B3. Auditeur de sécurité « prompt injection »
- **Idée** : outil qui attaque une mini-application LLM avec un jeu de prompts malveillants et produit un rapport (OWASP Top 10 LLM).
- **Compétences** : SEC, EVAL, API, DEPLOY
- **Faisabilité** : moyenne/bonne. Angle original, attention à rester dans un cadre éducatif sur une cible que tu contrôles.

## C. Idées « autres domaines » (hors Technobel direct, mais défendables)

### C1. Assistant de documentation d'un dépôt de code
- **Idée** : RAG sur un repo (code + README) ; l'utilisateur pose des questions et obtient des réponses avec références au fichier / ligne.
- **Compétences** : RAG, API, DAI, DEPLOY
- **Faisabilité** : bonne. Proche de A1 techniquement.

### C2. Traitement de documents scannés (factures, formulaires) → JSON
- **Idée** : modèle de vision pour extraire des champs structurés de documents scannés, validation Pydantic, export.
- **Compétences** : API, PY, EVAL, multimodal *(opt.)*
- **Faisabilité** : bonne. Lien avec ton idée « ETL fonds d'investissement » (extraction depuis PDF).

### C3. Assistant d'orientation pour demandeurs d'emploi / reconversion
- **Idée** : à partir d'un CV et d'un objectif, propose un parcours de formation avec justification. Variante de ton outil de recherche inversée.
- **Compétences** : API, RAG (catalogue de formations), SEC (RGPD fort), EVAL
- **Faisabilité** : moyenne. Sujet sensible (biais, données perso), mais riche pour la partie éthique.

## D. Propositions de secours du centre (Technobel)

> Ce sont trois applications de gestion, donc surtout du CRUD. Pour valider le Masterbadge, il faut que la **couche IA soit le cœur du projet**, pas un gadget. Les angles IA ci-dessous sont des pistes à valider.

### D1. Gestion des notes de frais
- **Angle IA** : photo ou PDF d'un ticket → extraction structurée (montant, TVA, date, fournisseur, catégorie) avec modèle de vision et validation Pydantic ; détection d'anomalies (doublon, montant hors politique) ; assistant qui répond aux règles de remboursement via RAG sur la politique interne.
- **Compétences** : API (JSON schema), PY, EVAL (golden dataset de tickets), SEC (données perso/financières), multimodal *(opt.)*, DEPLOY
- **Faisabilité 6 j** : bonne. Le CRUD est simple, l'extraction est mesurable. Proche de C2.
- **Risque** : sans vrais tickets, il faut un jeu synthétique.

### D2. Évaluation des formations liée à la DB de Technobel
- **Angle IA** : analyse automatique des commentaires libres (thèmes, sentiment, points récurrents) en sortie JSON ; synthèse par formation et par période ; question en langage naturel sur les résultats (agent qui interroge la DB via des outils, ou serveur MCP en lecture seule) ; visualisation dans Streamlit/Gradio.
- **Compétences** : API, AGENT (function calling / MCP), EVAL, SEC (RGPD, anonymisation, prompt injection via les commentaires), DEPLOY, interface *(opt.)*
- **Faisabilité** : moyenne/bonne. Dépend de l'accès à la DB réelle ; sinon schéma et données synthétiques.
- **Intérêt** : celle qui "parle" le plus à Technobel et qui couvre le plus de compétences. Recoupe A2.

### D3. Gestion du matériel (stock, utilisation, problèmes, prêts)
- **Angle IA** : signalement de problème en langage libre → classification et fiche structurée ; recherche sémantique dans l'historique des pannes (RAG) ; agent qui crée un prêt ou répond à « qui a le projecteur ? » via function calling ; suggestions de réapprovisionnement.
- **Compétences** : API, AGENT, RAG, SEC, DEPLOY (FastAPI + Docker)
- **Faisabilité** : bonne. Le domaine est simple, le risque est de finir avec un CRUD sans substance IA.
- **Lien possible** : A4 (serveur MCP) comme interface d'agent.

## E. Tes idées initiales (extrapolées)

> Reprises de `Cours_23_10_2026.md`. Tes notes étant courtes, la « fonctionnalité type » est **mon extrapolation** : corrige-la si elle ne reflète pas ton intention. Pour chaque idée, j'ai isolé un seul scénario réalisable en 6 jours.

### E1. ERP agricole : parcelles et commandes de travaux *(inspiration Sogesa)*
- **Fonctionnalité type** : un agriculteur dicte ou écrit « traiter la parcelle des Hauts, 4 ha, fongicide, jeudi » ; l'IA transforme la phrase en **commande de travaux structurée** (parcelle, surface, intervention, date, produit) et vérifie la cohérence avec l'historique de la parcelle (délai entre deux traitements, par exemple).
- **Compétences** : API (JSON schema), PY (Pydantic), AGENT (function calling pour lire les parcelles et créer la commande), RAG *(opt.)* sur la réglementation, DEPLOY
- **Faisabilité 6 j** : moyenne. Le modèle de données est large, il faut se limiter à parcelles + commandes.
- **Lien Technobel** : faible, sauf si on l'oriente vers le secteur agricole wallon.

### E2. ETL d'informations sur des fonds d'investissement *(inspiration F2C)*
- **Fonctionnalité type** : on dépose des documents publics d'un fonds (prospectus, rapports, fiches KIID) ; l'outil extrait des champs structurés (frais, politique d'investissement, risque, performances) et **génère une fiche PDF formatée** avec la page source de chaque donnée.
- **Compétences** : API (extraction JSON), PY, RAG (citation des sources), EVAL (golden dataset de fiches annotées à la main), SEC, DEPLOY
- **Faisabilité** : bonne si on part de PDF fournis. Le scraping est la partie risquée en temps, il vaut mieux l'écarter ou le réduire à une source.
- **Lien Technobel** : indirect. Même mécanique que C2 et D1.

### E3. Gestionnaire de projet de construction *(inspiration Shareworkernet)*
- **Fonctionnalité type** : l'utilisateur décrit un chantier (« rénovation d'une salle de 80 m², électricité et isolation ») ; l'IA propose un **découpage en tâches avec ordre, durées et estimation de coûts**, en s'appuyant sur une base de connaissances de l'entreprise (devis passés, prix unitaires) via RAG, et cite ses sources.
- **Compétences** : RAG, API (JSON structuré), EVAL (comparer à des projets réels passés), prompt engineering, calcul des coûts en tokens
- **Faisabilité** : moyenne. Il faut des données de référence ; on peut les synthétiser, mais la valeur de l'estimation reste difficile à valider.
- **Variante Technobel** : même mécanique appliquée à la **planification d'un parcours de formation** ou d'un projet IT.

### E4. Générateur de campagne D&D
- **Fonctionnalité type** : le MJ décrit le ton et les joueurs ; l'outil construit la campagne **étape par étape** (accroche, lieux, PNJ, rencontres) avec une **fiche JSON validée** à chaque étape, et garde la cohérence (un PNJ mort ne réapparaît pas). L'agent peut appeler des outils comme un lanceur de dés ou un générateur de rencontres équilibrées.
- **Compétences** : API, PY (Pydantic), AGENT (outils), prompt engineering, EVAL (cohérence), interface Streamlit/Gradio *(opt.)*
- **Faisabilité** : très bonne, c'est le plus ludique et le plus facile à démontrer. La mémoire de campagne (cohérence) est le point technique intéressant.
- **Lien Technobel** : faible, à défendre comme cas d'usage créatif de la génération structurée.

### E5. Outil citoyen : données des institutions publiques pour journalistes
- **Fonctionnalité type** : on indexe des documents publics (comptes rendus de conseils, questions parlementaires, budgets) ; l'utilisateur pose une question (« qu'a voté ma commune sur la mobilité cette année ? ») et obtient une réponse **avec citations précises** et une alerte quand la réponse n'est pas dans les sources.
- **Compétences** : RAG (extraction, découpage, base vectorielle, citations), EVAL (hallucinations), SEC, biais et éthique, DEPLOY
- **Faisabilité** : moyenne. Le gros du risque est la collecte et le nettoyage des documents ; il faut se limiter à une institution et un type de document.
- **Intérêt** : sujet fort sur l'éthique et la fiabilité, deux points du Masterbadge.

### E6. Recherche inversée d'entreprises pour candidatures spontanées
- **Fonctionnalité type** : un agent conversationnel interroge le candidat pour construire un **profil de contraintes structuré** (adresse, rayon, secteur, technologies, taille d'entreprise) ; l'outil cherche dans une source d'entreprises (BCE, annuaires) les entreprises correspondantes, les classe avec une justification, et **rédige un brouillon de candidature spontanée** adapté à chacune.
- **Compétences** : AGENT (agent + outils de recherche), API (profil en JSON), PY, SEC (données perso du candidat), EVAL, DEPLOY
- **Faisabilité** : moyenne. Choisir une seule source de données et un seul secteur au départ ; ne pas viser « toutes les entreprises sans présence en ligne ».
- **Lien Technobel** : fort. Il sert directement les stagiaires en fin de formation (stage, emploi) et recoupe A5 et C3.

---

## Grille de couverture (indicative)

| Idée | API | RAG | AGENT | EVAL | SEC | DEPLOY | Effort 6 j |
|---|---|---|---|---|---|---|---|
| A1 Assistant syllabus | ● | ● | | ○ | ○ | ● | faible |
| A2 Cartographe compétences | ● | | | ● | | ● | moyen |
| A3 Générateur d'exercices | ● | | | ○ | | ○ | faible |
| A4 Serveur MCP Technobel | ○ | | ● | | ○ | ○ | faible |
| A5 Veille marché IT | ● | | | | ○ | ● | élevé |
| A6 Triage de tickets | ● | | ○ | ● | ● | ○ | moyen |
| A7 Flashcards | ● | ○ | | ● | | ○ | faible |
| B1 Migration PHP → Python | ● | | | ● | | ○ | moyen |
| B2 Prompt lab + coûts | ● | | | ● | | ● | moyen |
| B3 Audit prompt injection | ● | | | ● | ● | ○ | moyen |
| C1 Doc d'un dépôt | ● | ● | | ○ | | ● | faible |
| C2 Scans → JSON | ● | | | ● | | ○ | moyen |
| C3 Orientation emploi | ● | ○ | | ● | ● | ○ | moyen |
| D1 Notes de frais | ● | ○ | | ● | ● | ○ | moyen |
| D2 Évaluation des formations | ● | | ● | ● | ● | ● | moyen/élevé |
| D3 Gestion du matériel | ● | ○ | ● | | ○ | ● | moyen |
| E1 ERP agricole | ● | ○ | ● | | | ● | moyen/élevé |
| E2 ETL fonds d'investissement | ● | ● | | ● | ○ | ○ | moyen |
| E3 Projet de construction | ● | ● | | ● | | ○ | moyen |
| E4 Campagne D&D | ● | | ● | ○ | | ○ | faible |
| E5 Outil citoyen | ○ | ● | | ● | ○ | ● | moyen/élevé |
| E6 Recherche inversée d'entreprises | ● | | ● | ○ | ● | ● | moyen |

● = cœur du projet · ○ = possible en complément

## Pistes de fusion à garder en tête pour l'étape suivante

- **A1 + A4** : assistant RAG exposé aussi via un serveur MCP.
- **A2 + B2** : cartographe de compétences avec banc d'essai de modèles.
- **A5 + ton outil de recherche d'entreprises** : même mécanique d'extraction, deux angles (offres vs entreprises).
- **D2 + A2** : l'évaluation des formations croisée avec la couverture des compétences.
- **D3 + A4** : gestion du matériel pilotée par un agent via un serveur MCP.
- **E6 + A5** : la recherche inversée d'entreprises alimentée par la veille marché IT.
- **E2 + D1 + C2** : tout ce qui est « document → champs structurés → rapport » partage la même mécanique ; choisir un seul domaine.
- **E3 + A2** : décomposition en tâches avec estimation, appliquée aux parcours de formation.
- **A7 + A3 + A1** : trois outils pédagogiques sur le même socle (document → contenu structuré). Flashcards, exercices et questions-réponses pourraient former une seule application, avec les flashcards comme premier module.
- **E5 + A1** : même architecture RAG avec citations, seul le corpus change.

## À clarifier

- Quelles données sont réellement accessibles (documents Technobel, offres d'emploi, schéma de la DB des évaluations) ? Cela départagera plusieurs idées.
- Les propositions D1 à D3 sont-elles à livrer telles quelles (périmètre imposé) ou peut-on les orienter librement vers un angle IA ?
