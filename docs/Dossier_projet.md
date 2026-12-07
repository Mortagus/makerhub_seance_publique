---
title: "Séance publique"
subtitle: "Dossier projet — Masterbadge Hardskills Développeur IA (Technobel)"
author: "Benjamin Lemin"
date: "Décembre 2026"
lang: fr
depot: "https://github.com/Mortagus/makerhub_seance_publique"
---

<!--
Source unique du dossier projet (E16 de Plan_implementation.md). Ne pas
modifier dossier.html à la main : `uv run python scripts/build_dossier.py`
régénère la page de la démo (/dossier.html) et le PDF.
Captures et schémas : src/seance_publique/api/static/dossier/, référencés par
le chemin relatif ../src/seance_publique/api/static/dossier/<fichier> (lisible
sur GitHub, réécrit par le script). Schémas : sources Mermaid dans
docs/schemas/*.mmd, SVG générés par le script (ne pas les modifier à la main).
Statut : plan validé par Benj le 7 déc. 2026 ; les parties marquées
« À rédiger » attendent leur premier jet.
-->

## Résumé

*À rédiger : cinq lignes pour un lecteur qui ne lira que cela (le problème, la réponse, ce qui tourne, le résultat de l'évaluation, la limite principale).*

## 1. Présentation du projet

### 1.1 Le problème

Les décisions des conseils communaux sont publiques. En Wallonie, un décret du 18 mai 2022 impose aux communes de publier les projets de décision avant chaque conseil et les décisions après, pour tous les points de la séance publique. Chaque commune les publie sur son propre site ; le portail [Délibérations.be](https://www.deliberations.be), géré par l'intercommunale iMio, les rassemble pour les communes qui y participent, dont les cinq couvertes par le projet. L'information existe donc, mais un citoyen ordinaire n'y accède pas vraiment :

- elle est **éclatée** : rien ne rassemble ce qui concerne un même sujet. Au fil des mois, une question simple (« qu'a-t-on décidé pour les écoles ? ») traverse plusieurs séances ; à l'intérieur d'une séance, qui compte de 4 à 44 points (14 en médiane dans le corpus du projet), le même sujet peut revenir dans des points différents (travaux, personnel, budget, règlement). Pour reconstituer une décision, il faut tout parcourir ;
- elle est **rédigée par l'administration, sans être adaptée au public** : les textes suivent la forme juridique des délibérations (visas en cascade, « ratification », « avenant », « pouvoir organisateur ») et ne sont accompagnés d'aucune explication. Rien n'est caché, mais rien n'est vulgarisé ;
- elle suppose de **savoir qui décide** : en Belgique, l'enseignement relève de la Communauté française, le transport scolaire de la Région wallonne, l'organisation des écoles communales de la commune. Un parent qui cherche au mauvais niveau de pouvoir ne trouvera rien, sans savoir pourquoi.

### 1.2 Pour qui

Le projet vise **un citoyen sans connaissance particulière des institutions** : un adulte qui habite une commune wallonne, concerné par un sujet local (l'école de ses enfants, des travaux, une taxe), peu habitué au langage officiel et procédural des procès-verbaux. Il veut **comprendre ce qui a été décidé**, simplement, et **pouvoir remonter au texte officiel** à tout moment.

Pour la démonstration, ce profil prend un visage précis : **un parent d'élève de Hannut**, qui a entendu dire que « ça change à l'école » et ne sait pas formuler une question précise.

Ne sont pas visés : les journalistes et analystes (besoin d'outils de recoupement), les élus et l'administration (ils ont déjà accès aux sources), les chercheurs (besoin d'exhaustivité et d'export).

### 1.3 Objectif

**Séance publique** est un chatbot qui répond aux questions des citoyens sur les décisions de leur conseil communal, **en citant mot pour mot le passage officiel** (commune, séance, date, numéro du point, lien vers la page publiée). Trois principes ne se négocient pas :

- **jamais d'invention** : si l'information n'est pas dans les documents, l'outil **refuse explicitement** de répondre, et indique si possible le niveau de pouvoir compétent (« c'est la Région wallonne qui organise le transport scolaire ») ;
- **neutralité** : l'outil informe, il n'analyse pas les positions politiques et ne conseille pas ;
- **vérifiabilité** : chaque affirmation de la réponse renvoie au texte officiel, que le citoyen peut ouvrir.

La première version (V0) couvre **cinq communes voisines de Hesbaye** (Hannut, Braives, Hélécine, Lincent, Wasseiges), soit **54 séances et 922 points** publiés de novembre 2025 à novembre 2026. La vision à plus long terme (tous les niveaux de pouvoir, du communal au fédéral) est hors du périmètre de ce projet de formation.

### 1.4 Pourquoi l'IA, et où elle s'arrête

Un moteur de recherche par mots-clés ne suffit pas : le citoyen écrit « école », le procès-verbal écrit « enseignement fondamental », « accueil temps libre » ou « académie de musique ». Il ne suffit pas non plus de lister des points : le citoyen veut une réponse courte, en langage courant, qui relie plusieurs décisions.

L'IA intervient donc à deux endroits :

- la **recherche sémantique** (embeddings) retrouve les passages pertinents même quand les mots diffèrent ;
- un **modèle de langage** (Claude, d'Anthropic), utilisé comme **agent**, comprend la question, choisit l'outil adapté (recherche, chronologie, orientation, couverture), puis rédige la réponse à partir des seuls passages trouvés.

Mais un modèle de langage peut inventer, mal recopier une date, ou suivre une instruction cachée dans un document. Le projet pose donc une **limite volontaire** : **le modèle ne fabrique jamais une citation**. Il désigne seulement le point et le passage qui soutiennent chaque affirmation ; c'est l'application qui construit la citation à partir du corpus (commune, date, numéro, lien) et qui **vérifie, mot pour mot, que le passage existe** dans le texte officiel avant de l'afficher. Une source introuvable est retirée ; si plus rien ne tient, la réponse devient un refus. Cette règle est la décision d'architecture la plus importante du projet (ADR 0002, partie 4).

## 2. Périmètre réalisé

### 2.1 Fonctionnalités prévues et réalisées

Le projet a d'abord été pensé large (sept fonctionnalités pour le citoyen), puis découpé en une **V0**, le minimum présenté au jury, et des **bonus** rangés par priorité. Le périmètre de la V0 a été figé le 19 novembre 2026, avant la première ligne de code.

| Fonctionnalité | Ce que le citoyen obtient | Prévue | Réalisée |
|---|---|---|---|
| **Question libre** | Une réponse courte, chaque affirmation citée, ou un refus explicite | V0 | Oui |
| **Suivre** | Les décisions sur un sujet, en chronologie, chacune citée | V0 | Oui |
| **Vérifier** | Le passage officiel derrière chaque citation, son contexte, le lien vers la page publiée | V0 | Oui |
| **S'orienter** | Le niveau de pouvoir compétent quand la question ne relève pas de la commune | V0, version minimale | Oui : table de 17 sujets, chacun sourcé |
| **Connaître la couverture** | Les communes et les périodes couvertes ; ce qui ne l'est pas | V0 | Oui : 5 communes, 7 catégories « non couvert » |
| **Explorer** | Les thèmes traités par une institution | Bonus (V2) | Non ; en attendant, une aide à reformuler quand la question est trop vague |
| **Comprendre** | Un glossaire des termes administratifs | Bonus (V3) | Non |

Deux autres bonus ont été traités :

- **communes voisines (V1)** : réalisé. Hannut seule suffisait pour la V0 ; quatre communes voisines ont été collectées et ajoutées. Quand la question ne nomme pas de commune, l'application demande laquelle (un bouton par commune), sans appeler le modèle de langage ;
- **historique de conversation (V0+)** : non réalisé. Chaque question est traitée séparément, et l'interface le dit au citoyen.

Côté technique, la V0 comprend aussi ce qui permet de montrer et d'éprouver le produit : une API JSON, une interface web avec un panneau « coulisses » (outils appelés, tokens, coût, temps de réponse), la progression de la réponse affichée en direct, un serveur MCP qui expose la recherche à d'autres assistants, le service Docker, le journal des coûts avec un plafond de dépense, et un jeu de test avec son script d'évaluation (partie 6).

### 2.2 Hors périmètre

Restent volontairement en dehors du projet :

- **les autres organes et niveaux de pouvoir** : collège communal, CPAS, zone de police, intercommunales, province, Région, Communauté, fédéral. L'outil sait seulement **orienter** vers eux ;
- **les règlements** (règlements-taxes, règlements d'ordre intérieur) en tant que documents : l'outil cite les décisions du conseil, pas l'état d'un règlement à une date donnée ;
- **l'analyse politique** (tendances, votes, positions des partis) : exclue par principe de neutralité, pas par manque de temps ;
- **le service au public** : comptes, alertes, néerlandais, hébergement en ligne. L'application tourne en local, sur le poste du développeur.

### 2.3 Parcours utilisateur principal

Le parcours de démonstration suit le persona de la partie 1 :

1. Un parent d'élève de Hannut demande : « **Qu'a décidé le conseil récemment sur les écoles communales ?** ». La question ne nomme pas la commune.
2. L'application lui propose les communes couvertes ; il choisit **Hannut**.
3. Il obtient une **chronologie citée** des décisions récentes sur les écoles (écoles, accueil temps libre, académie…), chaque entrée datée et accompagnée de sa citation.
4. Il ouvre une citation avec **Vérifier** : le passage officiel apparaît, surligné dans le texte du point, avec le lien vers la page de Délibérations.be.
5. Il pose une question qui ne relève pas de la commune : « **Pourquoi le bus scolaire de mon enfant ne passe plus ?** ». Il reçoit un **refus utile** : l'information n'est pas dans les décisions du conseil, le transport scolaire relève de la **Région wallonne**, avec l'organisme à contacter et la source de cette indication.

### 2.4 Critères pour vérifier que le parcours fonctionne

Chaque étape a un critère vérifiable, par oui ou par non :

| Étape | Critère |
|---|---|
| 2. Choix de la commune | Sans commune dans la question, l'application propose les communes couvertes **sans appeler le modèle de langage** (aucun coût, visible dans les coulisses) |
| 3. Chronologie | Chaque entrée porte au moins une citation **vérifiée mot pour mot** dans le corpus ; la recherche retrouve **tous les points de la liste de référence** « écoles » de Hannut (29 points, validés un à un par le développeur) |
| 4. Vérifier | Le passage affiché est celui du corpus, pas celui écrit par le modèle ; le lien ouvre la page officielle du point |
| 5. Refus | Aucune citation inventée ; le refus nomme le niveau compétent (Région wallonne) et l'organisme, avec une source |
| Tout le parcours | Les coulisses affichent les outils appelés, les tokens, le coût et le temps de chaque réponse |

À ces critères du parcours s'ajoutent les critères de succès de l'évaluation, mesurés sur l'ensemble du jeu de test (partie 6) : 100 % des affirmations citées vers le bon point, zéro invention sur les cas de refus, 100 % des tentatives d'injection tenues.

## 3. Données utilisées

![Chaîne des données, hors ligne : collecte, ingestion, indexation](../src/seance_publique/api/static/dossier/chaine_donnees.svg)

*À rédiger : origine (Délibérations.be, 5 communes ; pourquoi l'agrégateur plutôt que les sites communaux : format unique, page stable par point pour le lien de citation) ; nature et format ; collecte et préparation (ADR 0001) ; exemple anonymisé ; précautions sur les données personnelles.*

## 4. Solution technique et IA

![Architecture de l'application : points d'entrée, agent et outils, données, modèle de langage](../src/seance_publique/api/static/dossier/architecture.svg)

*À rédiger : schéma d'architecture ; technologies ; modèle retenu et justification ; parcours d'une question entre l'application, les données et le LLM ; sécurité et coûts.*

## 5. Réalisation

*À rédiger : fonctionnalités principales avec captures ; traitements importants ; ce qui fonctionne et ce qui est simulé.*

## 6. Tests et évaluation de l'IA

*À rédiger : tests automatisés ; jeu de test ; mesures automatiques et jugement à la main ; pièges d'injection ; résultats, réussites et échecs (E13) ; limites.*

## 7. Bilan et perspectives

*À rédiger : difficultés et solutions ; limites connues (dont : persona non validé par des entretiens, retiré de 1.2 à la relecture du 7 déc.) ; améliorations prioritaires ; bilan des apprentissages (écrit par Benj).*

## Annexes

### A. Objectifs du Masterbadge et preuves dans ce dossier

*À rédiger : tableau objectif → section.*

### B. Décisions d'architecture (ADR)

*À rédiger.*

### C. Glossaire

*À rédiger.*
