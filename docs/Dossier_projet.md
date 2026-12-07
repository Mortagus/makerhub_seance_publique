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

*À rédiger : problème à résoudre ; utilisateurs visés (persona) ; objectif ; intérêt de l'IA et sa limite volontaire (le LLM ne fabrique pas les citations, ADR 0002).*

## 2. Périmètre réalisé

*À rédiger : tableau des 7 fonctionnalités envisagées (prévue, réalisée, hors périmètre) ; parcours utilisateur principal (scénario du jury) ; critères pour vérifier qu'il fonctionne.*

## 3. Données utilisées

![Chaîne des données, hors ligne : collecte, ingestion, indexation](../src/seance_publique/api/static/dossier/chaine_donnees.svg)

*À rédiger : origine (Délibérations.be, 5 communes) ; nature et format ; collecte et préparation (ADR 0001) ; exemple anonymisé ; précautions sur les données personnelles.*

## 4. Solution technique et IA

![Architecture de l'application : points d'entrée, agent et outils, données, modèle de langage](../src/seance_publique/api/static/dossier/architecture.svg)

*À rédiger : schéma d'architecture ; technologies ; modèle retenu et justification ; parcours d'une question entre l'application, les données et le LLM ; sécurité et coûts.*

## 5. Réalisation

*À rédiger : fonctionnalités principales avec captures ; traitements importants ; ce qui fonctionne et ce qui est simulé.*

## 6. Tests et évaluation de l'IA

*À rédiger : tests automatisés ; jeu de test ; mesures automatiques et jugement à la main ; pièges d'injection ; résultats, réussites et échecs (E13) ; limites.*

## 7. Bilan et perspectives

*À rédiger : difficultés et solutions ; limites connues ; améliorations prioritaires ; bilan des apprentissages (écrit par Benj).*

## Annexes

### A. Objectifs du Masterbadge et preuves dans ce dossier

*À rédiger : tableau objectif → section.*

### B. Décisions d'architecture (ADR)

*À rédiger.*

### C. Glossaire

*À rédiger.*
