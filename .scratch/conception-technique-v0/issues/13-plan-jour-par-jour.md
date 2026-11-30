# Plan jour par jour et consolidation

Type: grilling
Status: resolved
Blocked by: 01, 02, 03, 04, 05, 06, 07, 08, 09, 10, 11, 12

## Question

Consolider les décisions dans `docs/Conception_technique.md` (Validé / Proposé / Ouvert) et écrire le plan ordonné : préalables (collecte, jeu de test, table d'orientation, premiers jets des notes), jours 10 à 17 déc. avec livrable, dépendances et critère de vérification de chaque étape, points de contrôle du 11 et du 15, temps de relecture du code chaque jour. Résolu à l'**approbation explicite** de Benj.

## Comments

- 30 nov. 2026, depuis « Évaluation » : étape préalable **passage à Python 3.14** (pyproject, `.python-version`, Docker, `uv run pytest`) ; préalable « jeu de test » au format `eval/jeu_de_test.toml` + `eval/pieges.toml` (30 cas au plus, injections et refus compris, au moins 3 sujets hors écoles) ; temps de **jugement à la main** (`jugements.csv`, ~100 affirmations par campagne) à prévoir pour la campagne finale et les 2 campagnes Sonnet de la note de choix du modèle.
- 30 nov. 2026, depuis « Architecture applicative » : préalables : groupes `app` / `cpu` / `gpu` dans `pyproject.toml` (torch CPU ou CUDA, un seul `uv.lock`), `.env.example`, Dockerfile à deux cibles ; **mesurer la durée d'indexation** (GPU sur le poste, et sur processeur en secours). ⚠️ Avec le passage à Python 3.14 (ticket « Évaluation »), vérifier que torch (CPU et CUDA), `chromadb` et `sentence-transformers` s'installent en 3.14. Ordre : `POST /api/questions` (JSON) d'abord, **SSE de progression après le jalon du jour 2**, repli sur le JSON en cas de retard ; MCP monté sur FastAPI (essai du *lifespan*, repli stdio). Vérifier dans la Console si une limite de dépense est disponible (Benj).
- 30 nov. 2026 : ticket réclamé, grilling en cours. Tour 1 posé (Q1 prompt système, Q2 documents de sortie, Q3 ADR, Q4 disponibilité et préalables avant le 10 déc., Q5 découpage des jours, Q6 relecture du code, Q7 ordre de repli, Q8 ordre des bonus, Q9 coût d'un modèle inconnu), en attente des réponses de Benj.
- 30 nov. 2026, réponses de Benj au tour 1 : Q2 (deux documents), Q3 (ADR 0002 à 0004), Q6 (relecture par étape), Q7 (ordre de repli : SSE, MCP HTTP, finitions UI, campagnes Sonnet) **validés**. Q1 : prompt système en anglais, textes publics en français ; un ticket dédié à l'amélioration du prompt pourra suivre l'implémentation. Q4 : cours du 1er au 9 déc., environ 24 h effectives (soirées) + quelques heures le week-end des 5-6 déc. ; commencer l'implémentation avant le 10 déc. ; Python 3.14 jugé sans risque (wheels déjà vérifiées sur PyPI par « Évaluation »). Q5 : découpage approuvé mais à redécaler pour démarrer avant le 10. Q8 : en suspens, Benj veut comprendre le coût de l'historique ; V1 reste incertaine (collecte des voisines non confirmée). Q9 : validé, avec tarifs dans un fichier modifiable à la main (et non plus en code). Tour 2 posé.
- 30 nov. 2026, tour 3 : R2-Q1 à R2-Q6 validés (H7 Ouvert assumé ; Q32 révisée ; calendrier avancé au 1er déc. ; cible interne le 9 déc., butoirs du 11 et du 15 maintenus ; V0+ seulement après les tâches du J5 ; tarifs dans `config/tarifs.toml`). R3 : **une seule session à la fois** (Benj craint les complications, et il ne reste aucune décision Proposé à affiner) ; pas de `to-tickets` (skill appelable par Benj seulement), les étapes du plan sont les unités de travail. Compréhension partagée confirmée ; documents rédigés, **en attente de l'approbation explicite du plan**.

## Answer

Tranché avec Benj le 30 nov. 2026 (grilling, 3 tours) ; **plan approuvé explicitement par Benj le 30 nov. 2026**, après deux ajouts demandés à la relecture : étape **E15 — Présentation au jury** (environ 8 h du 12 au 17 déc., objectifs évalués à l'oral ; durée de l'oral encore à préciser par Benj) et **image Docker dès E0**, éprouvée sur processeur en E2 (RAM, durée d'indexation), E11 réduite au service `compose` et au scénario rejoué depuis le conteneur.

- **Consolidation** : `docs/Conception_technique.md` (décisions par composant, résumées, ticket lié faisant foi) ; ADR [0002](../../../docs/adr/0002-citations-construites-et-verifiees-par-application.md) (citations construites et vérifiées par l'application) et [0003](../../../docs/adr/0003-boucle-agent-sans-framework.md) (boucle d'agent sans framework). L'ADR 0004 prévu (corpus JSONL source de vérité, ChromaDB dérivé) n'est pas écrit : il répète la conséquence de l'ADR 0001, et « Modèle de données » l'avait jugé facile à défaire.
- **Plan** : `docs/Plan_implementation.md`, étapes E0 à E14 avec livrable, dépendances, vérification et ligne `Statut` (unités de travail, pas de `to-tickets`).
- **Prompt système** : pas de ticket ; en anglais, textes publics en français, sans exemples au départ ; exigences dans la conception §7, rédaction en E5 ; un ticket d'amélioration pourra suivre. **H7 Ouvert, assumé** (campagne en français seulement s'il reste du temps et plus de 5 $).
- **Q32 révisée** : chaque préalable avant l'étape qui s'en sert. Développement dès le **1er déc.** (soirées, environ 24 h, et week-end des 5-6). Cible interne **9 déc.** (scénario en ligne de commande + premier passage du jeu de test) ; butoirs du 11 et du 15 inchangés ; l'avance sert de marge.
- **Relecture** : par étape (un commit, relecture, puis étape suivante), environ 1 h 30 par jour officiel. **Une seule session à la fois.**
- **Ordre de repli** : SSE, MCP HTTP (stdio), finitions de l'interface, campagnes Sonnet réduites à une. Jamais coupés : vérification des citations, refus, Docker, coûts, jeu de test.
- **Bonus** : ordre du cadrage inchangé ; V0+ (historique, version minimale d'environ une demi-journée) seulement après les tâches du J5 ; V1 seulement si les données des voisines arrivent.
- **Tarifs** : `config/tarifs.toml` modifiable à la main, relu au démarrage ; modèle inconnu = coût « inconnu », compté au tarif le plus cher pour le plafond.
