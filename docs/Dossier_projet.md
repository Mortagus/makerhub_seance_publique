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

*À rédiger : tableau des 7 fonctionnalités envisagées (prévue, réalisée, hors périmètre) ; parcours utilisateur principal (scénario du jury) ; critères pour vérifier qu'il fonctionne.*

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
