# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

Le dépôt contient la documentation (en français, dans `docs/`), le script de collecte de Délibérations.be (`scripts/collect_deliberations.py`, projet `uv`) et l'application en cours d'implémentation (paquet `src/seance_publique/`, commande `uv run seance-publique --help` ; avancement dans `docs/Plan_implementation.md`).

- Raccourcis : `make` liste les cibles du `Makefile` (`make check` pour les quatre vérifications, `make docker-test` pour les tests dans l'image, `make docker-up`, `make deck`…).
- Tests : `uv run pytest` ; types : `uv run mypy` (configuré sur `src/`, plugin pydantic) ; style : `uv run ruff format` puis `uv run ruff check` ; les quatre passent avant chaque commit
- Évaluation : `uv run seance-publique evaluer [--cas …] [--modele …]` (payant, environ 0,11 $ pour les 30 cas avec Haiku ; `export HF_HUB_OFFLINE=1` avant) ; résultats locaux dans `eval/resultats/`, résumé versionné dans `eval/resumes/`, jugements à la main dans le terminal : `--juger <dossier> [--cas …]` (`--synthese <dossier>` refait les rapports).
- Collecte : `uv run python scripts/collect_deliberations.py --commune <slug> [--commune <slug>…] [--persist]` (aide : `--help`). Délai de 120 s par requête, jamais deux exécutions en même temps. Corpus brut dans `data/raw/deliberations/<commune>/` (ignoré par git).
- Collecte sur serveur (Docker, `compose.yaml`) : `docs/Guide_collecte_serveur.md`, lié depuis `README.md`.
- Présentation au jury : squelette et décisions dans `docs/Presentation_jury.md` ; deck généré par `scripts/build_presentation.js` vers `dist/Presentation_jury.pptx` (`make deck` ; outils du poste en tête du script). Captures du dossier et du deck : `make captures` (`scripts/capture_screens.js`, serveur lancé, payant, environ 0,05 $), puis `uv run python scripts/build_dossier.py --pdf` et `make deck`. Le texte des diapositives fait foi dans le script : mots-clés à l'écran, explications dans les notes du présentateur.

## Le projet

**Séance publique** : un chatbot qui répond aux questions des citoyens sur les décisions des institutions publiques belges, en citant le passage officiel exact (institution, séance, date, page). Projet de formation personnel (Masterbadge Hardskills Dev IA, Technobel).

Le learning mode de la méthodologie globale ne s'applique pas ici : Claude Code implémente, Benj relit et valide (règles de travail dans `docs/Plan_implementation.md`).

Principes non négociables :

- **Refus explicite** si l'information n'est pas dans les documents (jamais d'invention), avec indication du niveau de pouvoir compétent quand c'est possible.
- **Neutralité** : l'outil informe, il n'analyse pas les tendances politiques.
- **Citoyen sans présupposé** de connaissance des institutions (`docs/Persona_citoyen.md`).

## Fonctionnalités envisagées

- **Question libre** : réponse courte, citée, ou refus explicite.
- **Explorer** : voir les thèmes traités par une institution.
- **Suivre** : dernières décisions sur un sujet, en chronologie citée.
- **Vérifier** : accéder au passage officiel derrière chaque citation.
- **Comprendre** : glossaire des termes administratifs.
- **Connaître la couverture** : savoir quelles communes et quelles périodes sont couvertes.
- **S'orienter** : savoir quel niveau de pouvoir est compétent.

## Scénario de test (validé par Benj le 26 oct. 2026)

Un parent d'élève de Hannut demande « Qu'a décidé le conseil récemment sur les écoles communales ? », choisit Hannut parmi les communes couvertes (la question ne nomme pas la commune ; étape ajoutée le 2 déc. 2026, `Conception_technique.md` §5 bis), obtient une chronologie citée, ouvre une citation pour voir le passage officiel, puis pose une question hors périmètre (compétence de la Région) et reçoit un refus utile qui indique le niveau compétent.

## Pour aller plus loin

- Périmètre, priorités et versions : `docs/Cadrage_V0.md`. Vision complète : `docs/OnePager_projet.md`.
- Stack, contraintes techniques, règle de scope, conventions de documentation, reprise de séance : `docs/Contexte_technique_et_conventions.md`.
- Décisions techniques de la V0 : `docs/Conception_technique.md` (ADR dans `docs/adr/`). **Plan d'implémentation approuvé, étapes E0 à E16 avec statut** : `docs/Plan_implementation.md` (règles de travail en tête : une seule session à la fois, un commit par étape relu par Benj, seules les décisions Validé sont codées).
- Faiblesses observées et pistes d'amélioration (rien de décidé, après le jury) : `docs/Pistes_amelioration.md` ; y noter tout nouveau constat.
- Où on en est et prochaine étape : `docs/Reprise.md` (à lire en début de séance, à mettre à jour en fin de séance).

## Agent skills

### Issue tracker

Issues et specs en markdown local sous `.scratch/<feature>/` (versionnées avec le code, pas dans les issues GitHub). See `docs/agents/issue-tracker.md`.

### Domain docs

Single-context : un `GLOSSARY.md` et `docs/adr/` à la racine (créés à la demande). See `docs/agents/domain.md`.
