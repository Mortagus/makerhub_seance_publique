# Contexte technique et conventions

> Détails sortis de `CLAUDE.md` pour le garder court. Le périmètre et les priorités par version sont dans `Cadrage_V0.md`, la vision complète dans `OnePager_projet.md`.

## Contexte du projet

Projet de formation (Masterbadge Hardskills Dev IA, Technobel), porté par Benjamin Lemin. Destinataire du one-pager : Simon (coordinateur de la formation). Nom du projet décidé (« Séance publique »), disponibilité non vérifiée.

Mode de collaboration : projet personnel, pas un exercice de formateur. Benj apprend encore les technologies : expliquer les choix non évidents et les idiomes Python/LLM, sans pédagogie exhaustive. Cadrer et clarifier les spécifications **avant** de produire du code assisté.

## Grille d'évaluation et règle de scope

`Grille_competences_Masterbadge.md` liste les objectifs du Masterbadge que le projet doit démontrer (but : mettre en évidence les acquis de la formation, pas seulement livrer un produit). **Toute nouvelle fonctionnalité doit pointer vers un objectif de la grille ; sinon, en discuter avec Benj avant de la développer.**

Le serveur MCP (minimal, un outil) est obligatoire. Autres preuves à produire au fil de l'eau : journal de relecture du code généré, journal tokens/coût (journaliser dès le premier appel LLM), note sécurité/éthique/légale.

Calendrier : 6 jours officiels les 10, 11, 14, 15, 16, 17 décembre 2026 (+ week-end 12-13 en charge légère), jury le 18 décembre.

## Stack prévue (décisions)

Python (venv, Pydantic), extraction/découpage de PDF, **ChromaDB** avec métadonnées (institution identifiée par code Statbel, date, thème), API LLM avec sorties structurées, agent + outils (thèmes, décisions, recherche, glossaire), **FastAPI** servant une interface HTML/CSS/JS simple (Streamlit écarté), Docker. Prompts des agents en anglais (hypothèse H7, non testée : à mesurer).

## Contraintes techniques issues des tests de sources

- Les PV sont **longs** (9 à 65 pages) et mélangent beaucoup de sujets : découper **par point à l'ordre du jour** (titres en majuscules type « ENSEIGNEMENT – … », formules récurrentes) pour obtenir de bonnes citations.
- Texte extrait directement des PDF (pas d'OCR nécessaire sur les 5 documents testés).
- Base de données = PDF des sites communaux. **Délibérations.be** = complément seulement : API fermée, `robots.txt` avec délai de 120 s, contenu non vérifié.
- **Conditions de réutilisation des sites communaux non encore lues** (action A2) : à vérifier avant tout scraping à grande échelle.
- Sécurité à traiter explicitement : injection de prompt présente dans les documents, données personnelles (désignations de personnel enseignant), biais.
- Jeu de test de référence de 20 à 30 questions, incluant des cas de **refus attendu** et de **chronologie** (premiers candidats pour Hélécine, à adapter : `Cas_test_Helecine.md` §5).

## Conventions de documentation

- Marqueurs de fiabilité : ✅ vérifié sur une source, ⚠️ supposition/connaissance générale à vérifier. Les conserver et ne pas promouvoir un ⚠️ en ✅ sans source.
- `Suivi_selection_source.md` tient le journal des décisions et le statut des hypothèses (H1…H8) : le mettre à jour quand une décision est prise.
- `OnePager_projet.md` = vision complète ; `Cadrage_V0.md` = périmètre réellement tenu. Ne pas mélanger les deux.
- Doc en français ; code, commentaires et commits en anglais.
- **Reprise de séance** : en début de séance, lire le bloc « Prochaine étape » de `Reprise.md` ; en fin de séance, le mettre à jour sur place. Ne pas créer d'autre document de suivi. Les décisions durables vont dans `Suivi_selection_source.md` (journal), pas dans `CLAUDE.md`.
