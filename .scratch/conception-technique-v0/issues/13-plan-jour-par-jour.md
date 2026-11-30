# Plan jour par jour et consolidation

Type: grilling
Status: open
Blocked by: 01, 02, 03, 04, 05, 06, 07, 08, 09, 10, 11, 12

## Question

Consolider les décisions dans `docs/Conception_technique.md` (Validé / Proposé / Ouvert) et écrire le plan ordonné : préalables (collecte, jeu de test, table d'orientation, premiers jets des notes), jours 10 à 17 déc. avec livrable, dépendances et critère de vérification de chaque étape, points de contrôle du 11 et du 15, temps de relecture du code chaque jour. Résolu à l'**approbation explicite** de Benj.

## Comments

- 30 nov. 2026, depuis « Évaluation » : étape préalable **passage à Python 3.14** (pyproject, `.python-version`, Docker, `uv run pytest`) ; préalable « jeu de test » au format `eval/jeu_de_test.toml` + `eval/pieges.toml` (30 cas au plus, injections et refus compris, au moins 3 sujets hors écoles) ; temps de **jugement à la main** (`jugements.csv`, ~100 affirmations par campagne) à prévoir pour la campagne finale et les 2 campagnes Sonnet de la note de choix du modèle.
- 30 nov. 2026, depuis « Architecture applicative » : préalables : groupes `app` / `cpu` / `gpu` dans `pyproject.toml` (torch CPU ou CUDA, un seul `uv.lock`), `.env.example`, Dockerfile à deux cibles ; **mesurer la durée d'indexation** (GPU sur le poste, et sur processeur en secours). ⚠️ Avec le passage à Python 3.14 (ticket « Évaluation »), vérifier que torch (CPU et CUDA), `chromadb` et `sentence-transformers` s'installent en 3.14. Ordre : `POST /api/questions` (JSON) d'abord, **SSE de progression après le jalon du jour 2**, repli sur le JSON en cas de retard ; MCP monté sur FastAPI (essai du *lifespan*, repli stdio). Vérifier dans la Console si une limite de dépense est disponible (Benj).
