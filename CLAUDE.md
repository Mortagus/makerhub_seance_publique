# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## État du dépôt

Phase de **cadrage uniquement** : il n'y a pas encore de code, de build, de lint ni de tests. Tout le contenu est dans `docs/` (en français). Quand le code arrivera, mettre à jour ce fichier avec les vraies commandes (venv, lancement FastAPI, tests, Docker).

Projet de formation (Masterbadge Hardskills Dev IA, Technobel) : **Séance publique**, porté par Benjamin Lemin, destinataire du one-pager : Simon (coordinateur de la formation). Nom du projet décidé, disponibilité non vérifiée.

## Le produit

Chatbot RAG qui répond aux questions des citoyens sur les décisions des institutions publiques belges, avec **citation exacte du passage officiel** (institution, séance, date, page). Principes non négociables :

- **Refus explicite** si l'information n'est pas dans les documents (jamais d'invention), avec indication du niveau de pouvoir compétent quand c'est possible (« refus utile »).
- **Neutralité** : l'outil informe, il n'analyse pas les tendances politiques (niveau « tendance » écarté, version future avec garde-fous).
- Public : citoyen sans présupposé de connaissance des institutions (`docs/Persona_citoyen.md`, à valider).

## Périmètre V0 (6 jours) — `docs/Cadrage_V0.md` fait foi

- **Une ou deux communes wallonnes** (commune de départ : voir `docs/Suivi_selection_source.md` §1 et §6), documents en **français uniquement**.
- Documents : **ordres du jour et procès-verbaux** du conseil communal (palier 1 de `docs/Typologie_documents.md`). Pas de règlements, budgets, arrêtés ; pas d'autres niveaux de pouvoir ; pas de comptes utilisateurs ni d'alertes.
- Thèmes : **liste fixe de 30 « matières » de Délibérations.be**, étiquetage par LLM à l'ingestion (sortie JSON structurée, Pydantic). « Écoles communales » n'est qu'un exemple de démonstration, pas une limite du périmètre.
- Priorités : indispensables = question libre citée/refusée, Explorer (thèmes d'une commune), Suivre (dernières décisions d'un sujet), Vérifier (accès au passage). Souhaitables = glossaire (~30 termes), couverture. Optionnel = Orienter, 2e commune, serveur MCP (retirables si retard).
- Livraison : V0 = ingestion + Q/R citée + interface simple, validée sur 20 questions de test ; V1 = Explorer/Suivre/glossaire + FastAPI + Docker + suivi des tokens.

## Grille d'évaluation et règle de scope

`docs/Grille_competences_Masterbadge.md` liste les objectifs du Masterbadge que le projet doit démontrer (but du projet : mettre en évidence les acquis de la formation, pas seulement livrer un produit). **Toute nouvelle fonctionnalité doit pointer vers un objectif de la grille ; sinon, en discuter avec Benj avant de la développer.** Le serveur MCP (minimal, un outil) est obligatoire malgré ce que suggérait l'ancien cadrage. Autres preuves à produire au fil de l'eau : journal de relecture du code généré, journal tokens/coût (journaliser dès le premier appel LLM), note sécurité/éthique/légale.

Calendrier : 6 jours officiels les 10, 11, 14, 15, 16, 17 décembre 2026 (+ week-end 12-13 en charge légère), jury le 18 décembre. Commune de départ : voir `docs/Suivi_selection_source.md` ; limite du nombre de communes à fixer et à annoncer au jury.

Mode de collaboration : projet personnel, pas un exercice de formateur. Benj apprend encore les technologies, donc expliquer les choix non évidents et les idiomes Python/LLM, mais sans pédagogie exhaustive. Cadrer et clarifier les spécifications **avant** de produire du code assisté.

## Stack prévue (décisions)

Python (venv, Pydantic), extraction/découpage de PDF, **ChromaDB** avec métadonnées (institution identifiée par code Statbel, date, thème), API LLM avec sorties structurées, agent + outils (thèmes, décisions, recherche, glossaire), **FastAPI** servant une interface HTML/CSS/JS simple (Streamlit écarté), Docker. Prompts des agents en anglais (hypothèse H7, non testée : à mesurer).

## Contraintes techniques issues des tests de sources

- Les PV sont **longs** (9 à 65 pages) et mélangent beaucoup de sujets : découper **par point à l'ordre du jour** (titres en majuscules type « ENSEIGNEMENT – … », formules récurrentes) pour obtenir de bonnes citations.
- Texte extrait directement des PDF (pas d'OCR nécessaire sur les 5 documents testés).
- Base de données = PDF des sites communaux. **Délibérations.be** = complément seulement : API fermée, `robots.txt` avec délai de 120 s, contenu non vérifié.
- **Conditions de réutilisation des sites communaux non encore lues** (action A2) : à vérifier avant tout scraping à grande échelle.
- Sécurité à traiter explicitement : injection de prompt présente dans les documents, données personnelles (désignations de personnel enseignant), biais.
- Jeu de test de référence de 20 à 30 questions, incluant des cas de **refus attendu** et de **chronologie** (premiers candidats, pour Hélécine donc à adapter : `docs/Cas_test_Helecine.md` §5).

## Conventions de documentation

- Les docs utilisent des marqueurs de fiabilité : ✅ vérifié sur une source, ⚠️ supposition/connaissance générale à vérifier. Les conserver et ne pas promouvoir un ⚠️ en ✅ sans source.
- `docs/Suivi_selection_source.md` tient le journal des décisions et le statut des hypothèses (H1…H8) : le mettre à jour quand une décision est prise.
- `OnePager_projet.md` = vision complète ; `Cadrage_V0.md` = périmètre réellement tenu. Ne pas mélanger les deux.
- Doc en français ; code, commentaires et commits en anglais.
- **Reprise de séance** : en début de séance, lire le bloc « Prochaine étape » de `docs/Reprise.md` ; en fin de séance, le mettre à jour sur place. Ne pas créer d'autre document de suivi. Les décisions durables vont dans `docs/Suivi_selection_source.md` (journal), pas dans `CLAUDE.md`.

## Agent skills

### Issue tracker

Issues et specs en markdown local sous `.scratch/<feature>/` (pas de remote git). See `docs/agents/issue-tracker.md`.

### Domain docs

Single-context : un `GLOSSARY.md` et `docs/adr/` à la racine (créés à la demande). See `docs/agents/domain.md`.
