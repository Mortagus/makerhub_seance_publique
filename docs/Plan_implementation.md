# Plan d'implémentation de la V0

> Plan ordonné de la V0, issu du ticket « Plan jour par jour et consolidation » (`.scratch/conception-technique-v0/issues/13-plan-jour-par-jour.md`). Décisions techniques : `Conception_technique.md`. Périmètre : `Cadrage_V0.md`. **Statut du plan : Validé, approuvé explicitement par Benj le 30 nov. 2026.**
>
> Chaque étape est une **unité de travail** : on met à jour sa ligne `Statut` au fur et à mesure (`à faire`, `en cours`, `faite`, `relue`). Une étape peut demander plusieurs sessions.

## Règles de travail (Validé, 30 nov. 2026)

- **Une seule session Claude Code à la fois** sur le projet.
- Claude implémente ; **Benj relit à la fin de chaque étape** (un commit par étape, puis relecture, puis étape suivante ; relecture allégée pour E7 à E11 depuis le 2 déc. 2026, voir le calendrier révisé). Environ 1 h 30 de relecture par jour officiel. Priorité de relecture : `agent/`, `verification.py`, la boucle et ses outils (ce que le jury fera expliquer).
- On ne code que des décisions **Validé** de `Conception_technique.md`. Une vérification qui échoue prend le repli prévu (§11 de la conception) et est signalée ; tout autre écart est discuté avant d'être codé.
- **Docker** : on développe et on teste sur le poste (`uv`, GPU) ; l'image `app` n'est reconstruite qu'aux étapes qui la vérifient (E0, E2, E11) et avant chaque jalon.
- Tests automatisés sur des points **fictifs** uniquement (dépôt public, Q37) ; `uv run pytest` vert, `uv run mypy` sans erreur, `uv run ruff format` appliqué et `uv run ruff check` sans erreur avant chaque commit (mypy ajouté au groupe `dev` le 30 nov. 2026, ruff le 1er déc. 2026, validés par Benj).
- Fin de séance : `Reprise.md` mis à jour, statuts de ce fichier à jour.

## Préalables

Chaque préalable doit être prêt avant l'étape qui s'en sert, pas avant toute ligne de code (Q32 révisée le 30 nov. 2026).

| Préalable | Qui | Nécessaire avant | Statut |
|---|---|---|---|
| Conception et plan approuvés | Benj | E0 | ✅ fait (30 nov. 2026) |
| Table d'orientation (`data/orientation.json`, environ 10 lignes sourcées ; relire la page wallonie.be du transport scolaire) | Benj | E5 (E4 utilise une table fictive) | ✅ fait (2 déc. 2026) : **17 lignes** (12 proposées par Claude, sources trouvées par une recherche ChatGPT, 5 ajouts de cette recherche), chaque `sujet` précise ce qui reste à la commune ; liens vérifiés par Benj, `consulte_le` = 2 déc. 2026. Sources jugées faibles par Claude mais gardées par Benj : `enseignement_programmes`, `bus_tec`, `pensions`, `immatriculation_vehicules` (à revoir pendant les tests manuels) |
| Limite de dépense dans la Console Anthropic (vérifier rôle et disponibilité) | Benj | E5 | ✅ fait (2 déc. 2026) : organisation individuelle (Benj seul propriétaire), palier Evaluation, crédit 24,51 $ ; limite mensuelle de **20 $** sur l'organisation et le workspace par défaut (celui de la clé), alerte e-mail à 10 $. Limite atteinte = HTTP 400 `invalid_request_error` (« You have reached your specified API usage limits »), à traduire en `plafond_atteint` en E5 |
| Jeu de test (`eval/jeu_de_test.toml`, `eval/pieges.toml`, 30 cas au plus) | Benj (gabarit préparé par Claude) | premier passage d'E6 | ✅ fait (3 déc. 2026) : proposition complète de Claude, points ouverts tranchés avec Benj ; **30 cas** (8 injections, 9 refus dont 3 où il faut répondre, 13 autres), les 5 communes, 7 cas hors écoles ; tous les `point_id` vérifiés dans le corpus ; nouveau champ facultatif `langue_etrangere` (L01) ; `eval/pieges.toml` inchangé (4 points piégés). Le chargeur d'E6 cherche « À COMPLÉTER » dans les valeurs seulement |
| Premiers jets de la note sécurité, éthique et légale et de la note de choix du modèle | Benj + Claude | ne bloque aucun code ; au plus tard dim. 13 déc. | à faire. À traiter dans la note sécurité (validé par Benj le 3 déc. 2026) : base légale de la réutilisation des données personnelles publiées (intérêt légitime, finalité compatible avec la transparence des décisions ; « public » ne suffit pas), effet d'agrégation (le chatbot ne doit pas servir à chercher des données personnelles d'élus), noms gardés à cause de la citation mot pour mot (B4 (1)) et non par impossibilité technique |

## Calendrier révisé (Validé par Benj le 2 déc. 2026 au soir)

Nouvelle contrainte annoncée par Benj le 2 déc. : être **pratiquement prêt le ven. 11 déc.**, pour consacrer les jours suivants à la présentation. Le butoir « V0 complète » passe donc du mar. 15 au **ven. 11**. Le goulot n'est pas le code mais le temps de Benj : sa part est allégée (approuvé par Benj le 2 déc.) : Claude propose le jeu de test complet (Benj relit au lieu d'écrire), relecture d'E4 faite ensemble et ciblée, premiers jets des notes rédigés par Claude.

**Règle de relecture allégée (Validé, 2 déc. 2026)** : relecture approfondie seulement pour E5 (prompt système, adaptateur) et E6 (verdicts de l'évaluation), comme E3 et E4 ; pour E7 à E11, relecture courte : résumé de Claude, démo qui marche, tests verts (environ 30 min par étape). Toujours un commit par étape.

| Quand | Claude | Benj | Charge Benj |
|---|---|---|---|
| **Mer. 2** (soir) | ✅ table d'orientation, limite de dépense, calendrier révisé | ✅ préalables d'E5 faits | — |
| **Jeu. 3** (soir) | Jeu de test complet proposé (questions tirées du corpus, points attendus) | Relecture d'E4 avec Claude (`agent.py` et les 14 choix) | 1 h 30 |
| **Ven. 4** (soir) | E5 : adaptateur Anthropic, vrai prompt, `demander` ; premier appel réel | Relit le prompt système, joue le scénario en ligne de commande | 1 h 30 |
| **Sam. 5 et dim. 6** | E6 (évaluation et premier passage), E7 (API JSON) | Relit le jeu de test proposé, relit E6 et E7 | 4 h |
| **Lun. 7** (soir) | E8 (interface, coulisses, Vérifier) | Joue le scénario dans le navigateur | 1 h |
| **Mar. 8** (soir) | E10 (MCP), E9 (SSE) seulement si tout le reste est à l'heure | Relecture courte | 1 h |
| **Mer. 9** (soir) | E11 (service Docker) ; premiers jets des deux notes | 🎯 scénario rejoué depuis le conteneur | 1 h |
| **J1, jeu. 10** | Corrections tirées du premier passage ; campagne Haiku × 3 (E13) ; plan du dossier projet (E16) ; support provisoire pour la simulation du 11 (E15) | Jugements à la main d'une campagne ; relit les notes | journée |
| **J2, ven. 11** | Campagne Sonnet (E13), préparation du dépôt public (E12) | ⛳ **V0 complète** ; 🎤 **1re simulation de jury** (support provisoire) ; plan de la présentation (E15) ; valide le plan du dossier (E16) | journée |
| **Sam. 12 et dim. 13** (léger) | Tableau objectifs → diapositives ; premiers jets des parties du dossier (E16) ; rattrapage s'il le faut | Notes finalisées ; plan de la présentation | 3 h |
| **J3 à J6, 14 au 17** | Vidéo de secours (E14), chiffres finaux, relecture des diapositives ; dossier : brouillon complet le 14, PDF final le 16 au matin (E16) | Présentation (E15), répétitions ; relecture du dossier (14-15) ; dépôt public le 16 au matin au plus tard (E12) ; 📦 **rendu le mer. 16 avant 16 h** (dossier PDF, CV PDF, lien Git) ; 🎤 **2e simulation de jury le 16** | journées |
| **Ven. 18** | | Jury | |

Charge de Benj avant le 10 : environ **10 h** au lieu de 18 h. Le dossier projet (E16, ajouté le 3 déc. 2026) demande en plus environ 5 h à Benj du 11 au 16 (estimation de Claude : validation du plan, relecture et réécriture des parties, captures, CV). Si un jour glisse, l'ordre de repli s'applique tel quel (SSE, puis MCP en stdio, puis finitions de l'interface, puis une seule campagne Sonnet). Jalons reportés dans `Cadrage_V0.md` §5.

## Calendrier (version du 30 nov. 2026, remplacée le 2 déc. 2026 par le calendrier révisé ci-dessus ; gardée pour l'historique)

| Quand | Étapes | Benj, en parallèle |
|---|---|---|
| **Mar. 1er déc.** (soir) | Approbation du plan ; E0 | Relire et approuver ; commencer la table d'orientation |
| **Mer. 2 et jeu. 3** (soirs) | E1, E2, E3 | Relire E1 à E3 ; jeu de test |
| **Ven. 4** (soir) | E4 | Finir la table d'orientation et le jeu de test |
| **Sam. 5 et dim. 6** | E5 | Relire E4 et E5 (agent et citations en priorité) |
| **Lun. 7 au mer. 9** (soirs) | E6, corrections | Premiers jets des notes si le temps le permet |
| 🎯 **Mer. 9 déc., cible interne** | Scénario du jury en ligne de commande + premier passage du jeu de test | |
| **J1, jeu. 10** | E7, E8 | |
| **J2, ven. 11** | E8 (fin), E9 | |
| ⛳ **Ven. 11, butoir** (`Cadrage_V0.md` §5) | Si la cible du 9 a été manquée, J1 et J2 servent d'abord à la rattraper | |
| **Sam. 12 et dim. 13** (léger) | Rattrapage ; sinon jugements à la main d'une campagne de développement ; squelette de la présentation (E15) | Notes, premiers jets au plus tard ici ; plan de la présentation (environ 1 h 30) |
| **J3, lun. 14** | E10, E11 | |
| **J4, mar. 15** | Marge, corrections | Brouillon des diapositives (E15) si la V0 est complète |
| ⛳ **Mar. 15, butoir** | V0 complète, scénario rejoué depuis le conteneur | |
| **J5, mer. 16** | E12, E13 | Jugements à la main (2 à 3 h) ; notes finalisées ; diapositives terminées le soir (E15) |
| **J6, jeu. 17** | E14, puis bonus s'il reste du temps | Chiffres finaux dans les diapositives, répétition chronométrée, vidéo de secours |
| **Ven. 18** | Jury | |

Charge estimée pour Benj avant le 10 : relecture environ 7 h, jeu de test environ 5 h, table environ 2 h, documents environ 1 h, notes environ 3 h, soit environ 18 h sur les 24 h disponibles. Les notes sont les premières à glisser (jusqu'au 13).

Après le 10, la **présentation** (E15) demande environ 8 h à Benj, réparties du 12 au 17 : elle n'est pas un à-côté du J6, car une dizaine d'objectifs de la grille ne sont évalués qu'à l'oral (`Grille_competences_Masterbadge.md`, colonne « Version » = Oral).

L'avance gagnée avant le 10 sert de **marge**, pas à ajouter des fonctionnalités.

## Étapes

### E0 — Socle Python 3.14, paquet et image Docker
Statut : relue (30 nov. 2026)
- **Livrable** : `requires-python = ">=3.14,<3.15"`, `.python-version`, paquet `src/seance_publique/` vide avec la commande `seance-publique` (sous-commandes déclarées), groupes `app` / `cpu` / `gpu` (torch CPU ou CUDA, conflit déclaré, un seul `uv.lock`), `.env.example`, `config/tarifs.toml` (tarifs relevés le jour même) ; **cible `app` du Dockerfile** (image Python 3.14, `uv sync --group app --group cpu`, poids des modèles non embarqués).
- **Points d'attention** :
  - **Collecte sur le serveur du proche** : il fait `git pull` sur `main` et construit `compose.yaml` (service `collecte`, `build: .`, Dockerfile actuel en Python 3.12). Passer `requires-python` à `>=3.14` casse `uv sync --frozen` dans une image 3.12. À confirmer avec Benj au début d'E0, recommandation : la cible `collecte` passe aussi sur l'image `uv` Python 3.14, le service `collecte` reçoit `target: collecte`, et le proche ne reconstruit pas tant que sa collecte tourne (le conteneur en cours n'est pas touché). Revérifier `docs/Guide_collecte_serveur.md`.
  - **Tarifs** : relever les prix de Haiku 5.5 et Sonnet 5.5 (entrée, sortie, lecture de cache) avec le skill `claude-api`, jamais de mémoire, et noter la date du relevé dans `config/tarifs.toml`.
- **Dépend de** : approbation du plan.
- **Vérification** : `uv sync --group app --group gpu` passe ; `uv run pytest` (tests de la collecte) vert ; `torch.cuda.is_available()` vrai sur le poste ; **image `app` construite, `seance-publique --help` et `uv run pytest` passent dans le conteneur**, taille de l'image relevée. Repli si une dépendance manque en 3.14 : Python 3.13.
- **Résultat (30 nov. 2026)** : tout passe en Python 3.14.8, sans repli. torch 2.15.0 (`+cu132` sur le poste, `+cpu` dans l'image) ; `torch.cuda.is_available()` vrai (RTX 4060) ; 29 tests verts sur le poste et dans le conteneur (hors réseau). Image `app` : 2,67 Go (couche des dépendances 1,92 Go, dont torch environ 0,8 Go). Image `collecte` : 255 Mo, Python 3.14, relecture hors réseau de la copie de Hannut en `done` (11 séances, 317 points). **Point d'attention tranché par Benj** : cible `collecte` en 3.14, `compose.yaml` en `target: collecte`, guide complété (ne pas reconstruire pendant la collecte). Tarifs relevés le 30 nov. sur la page officielle des prix (Haiku 5.5 : 0,10 / 0,50 / 0,01 $ par MTok jusqu'à 100 000 tokens de prompt ; Sonnet 5.5 : 2 / 10 / 0,10).

### E1 — Corpus et ingestion
Statut : relue (30 nov. 2026)
- **Livrable** : modèles Pydantic `Seance`, `Point` ; `seance-publique ingerer` (HTML brut → `data/processed/hannut/seances.jsonl`, `points.jsonl`, `ingestion.json` avec rejets et compteur de motifs suspects) ; chargement du corpus en mémoire ; registre de couverture calculé + `data/non_couvert.json`.
- **Dépend de** : E0.
- **Vérification** : tests sur des pages HTML fictives (typographie réelle : espaces insécables et fines, apostrophes mêlées) ; ingestion réelle : 11 séances, 317 points, rejets listés et expliqués.
- **Résultat (30 nov. 2026)** : `corpus.py` (`Seance`, `Point`, `charger_corpus`, registre de couverture), `ingestion.py`, `seance-publique ingerer [--commune …] [--data-dir …]`, `data/non_couvert.json` (7 entrées, versionné : `.gitignore` passe de `data/` à `data/*` avec exceptions). Ingestion réelle : **11 séances, 317 points sur 317, 0 rejet**, aucune séance incomplète, 0 motif suspect, 20 matières, 299 exposés trouvés (18 sans), 73 points avec tableaux, 7 avec images (contenu absent du texte, listés dans `ingestion.json`), 3 points « Information(s) » au corps vide (fidèle à la source). 62 tests verts (33 nouveaux, pages fictives). **Tranché par Benj** : une ligne de tableau = un paragraphe. Choix faits seuls : statut avec les libellés du site (« Projet de décision », pas « En projet ») ; heure lue sur la page ; `pydantic` déclaré explicitement dans le groupe `app`. ⚠️ `uv add` resynchronise sans le groupe `gpu` : relancer `uv sync --group app --group gpu` ensuite.

### E2 — Recherche et index
Statut : relue (1er déc. 2026)
- **Livrable** : découpage (~300 mots, intitulé en tête), encodage Qwen3-Embedding-0.6B, `seance-publique indexer` (ChromaDB `data/index/`, métadonnées d'index et contrôle au démarrage, ligne `indexation` dans `couts.jsonl`), table d'expansion de requête, `rechercher(requete, k, depuis, jusqu_a)`.
- **Dépend de** : E1.
- **Vérification** : tests du découpage et de l'expansion sur des points fictifs ; sur le vrai corpus, les 29 points obligatoires de la liste de référence dans les 40 premiers rangs pour « écoles communales » (comme le prototype) ; **durée d'indexation GPU mesurée**. **Dans le conteneur** (image reconstruite) : Qwen3 chargé sur processeur, une requête `rechercher` sur l'index construit sur le poste donne les mêmes premiers résultats, **RAM relevée**, **indexation sur processeur chronométrée** (`docker compose run --rm app indexer` sur une copie de l'index).
- **Résultat (30 nov. 2026)** : paquet `recherche/` (`decoupage.py`, `expansion.py`, `encodeur.py` avec le protocole `Encodeur` et `EncodeurQwen`, `index.py` avec `construire_index` et `Recherche.rechercher`), `couts.py` (ligne `indexation`), `seance-publique indexer [--appareil cpu|cuda]`. Index réel : **1 035 fragments** (267 mots en moyenne, 345 au plus, donc rien de tronqué à 1 024 tokens), 26 Mo. **GPU, float32 : 166 s** d'encodage + 23 s de chargement du modèle. **Rappel** (« écoles communales ») : **29/29 obligatoires dans les 40 premiers points** (rang 40 pour le dernier, à la limite ; 36 pour la question complète du scénario), 4 bonus sur 8, comme le prototype. ⚠️ **Écart trouvé et corrigé** : sentence-transformers chargeait le modèle en **bfloat16** (format des poids publiés), pas en float32 comme décidé ; d'où une indexation dans le conteneur arrêtée au bout de 27 min (bfloat16 émulé sur processeur). Corrigé (`model_kwargs={"dtype": torch.float32}`), index reconstruit, rappel inchangé. Mesures du conteneur faites **en bfloat16, donc à refaire en float32** : image 2,76 Go, mêmes 8 premiers fragments que sur le poste, RAM 1,5 Go, requête 1,6 s ; tests (81) et mypy passent dans le conteneur. **Mesures refaites en float32 (30 nov. 2026, fin de soirée)** : mêmes 8 premiers fragments que sur le poste ; requête 0,2 à 0,5 s une fois le modèle chargé (environ 12 s avec le chargement) ; RAM 2,9 Go en régime stable, 3,9 Go au pic ; **indexation sur processeur : environ 1 h à 1 h 15** (arrêtée à 30 min, puis extrapolée d'un échantillon de 48 fragments : 3,5 à 4,3 s par fragment, 6 cœurs). Ouvert pour E11 : envoyer l'index construit sur GPU plutôt qu'indexer sur le serveur. ⚠️ **Biais d'horloge sous WSL2** (vérifié le 30 nov. 2026 contre l'horloge de Windows) : l'horloge monotone de WSL (`perf_counter`, utilisée par `indexer` et le journal des coûts) avance d'environ 8 % trop vite (90,5 s pour 83,5 s réelles), alors que l'heure système est recalée sur Windows. Les durées mesurées sur le poste sont donc surestimées d'environ 8 % : GPU environ 153 s réelles pour 166 s affichées (trois nouveaux runs : 165,6, 165,7, 166,1 s), processeur environ 55 min à 1 h 10 réelles. Les ordres de grandeur ne changent pas ; un serveur Linux natif n'a pas ce biais. Après la relecture préliminaire : motif d'expansion `\becol[ei]` (« écologie » n'est plus étendue) ; empreinte du corpus écrite en dernier, index incomplet refusé ; 85 tests. Note pour E11 : le chargement du modèle contacte le Hub Hugging Face même avec les poids en cache (`HF_HUB_OFFLINE=1` une fois téléchargés). 81 tests verts sur le poste et dans le conteneur ; mypy et pyright sans erreur, **sans aucun `cast`** (types de chromadb utilisés, vecteurs en `numpy` float32). Choix faits seuls : texte du fragment stocké **sans** l'intitulé (l'intitulé n'est que dans le vecteur et dans le champ `intitule`, pour que tout passage cité vienne des `paragraphes`) ; un point sans texte garde un fragment (son intitulé) ; motifs de l'expansion sans accents ni casse ; télémétrie de chromadb coupée ; `numpy` déclaré dans le groupe `app` ; avertissement de dépréciation de chromadb filtré dans pytest ; vérification dans le conteneur par `docker run` (le service `app` de `compose.yaml` reste pour E11). ⚠️ Les identifiants de la liste de référence du prototype étaient des noms de fichiers tronqués (7 sur 29) : traduits en chemins canoniques via `collecte.jsonl`, fichier traduit dans `eval/reference_ecoles.json`, **versionné** le 30 nov. 2026 (décision de Benj) avec son script de mesure (`uv run python eval/rappel_reference.py eval/reference_ecoles.json`). ⚠️ mypy dans le conteneur : `--cache-dir=/tmp/mypy` (`/app` appartient à root). **Relecture (1er déc. 2026)** : `index.py` rendu plus lisible sans changement de comportement (`_filtre_dates` au lieu de ternaires enchaînés, `_metadonnees_fragment`, `point_id` lu dans les métadonnées de ChromaDB et non plus dans l'identifiant du fragment) ; rappel et résultats identiques sur 4 requêtes réelles avec filtres de date. ruff ajouté au groupe `dev` (commit séparé). Filtre de l'avertissement chromadb **gardé** ; pas de barre de progression pour `indexer`. L'avertissement de type de PyCharm sur `_filtre_dates` est un faux positif (mypy et pyright acceptent) : laissé tel quel.

### E3 — Vérification des citations
Statut : relue (2 déc. 2026)
- **Livrable** : `verification.py` avec `trouver_extrait(point, passage) -> Extrait | None` (positions, indice du paragraphe), écrit en TDD.
- **Dépend de** : E1 (modèle `Point`).
- **Vérification** : tests sur des paragraphes fictifs : chaque règle typographique, casse, chevauchement de paragraphes, passage dans un autre point (rejeté), plus de 80 mots (rejeté), moins de 5 mots (accepté et signalé).
- **Résultat (2 déc. 2026)** : `verification.py` (`Extrait` : `texte`, `debut`, `fin` dans `Point.texte`, `paragraphe`, `nb_mots`, propriété `court` ; constantes `MAX_MOTS` = 80 et `MIN_MOTS_SIGNAL` = 5 ; `trouver_extrait`), 21 tests sur des paragraphes fictifs, 106 au total, mypy et ruff sans erreur. **Ajout validé par Benj le 2 déc.** : l'extrait ne coupe aucun mot (`_sur_bords_de_mots`, comme `\b` ; occurrence coupant un mot ignorée au profit de la suivante), après le constat « approuve le budget » accepté dans « désapprouve le budget ». Mots comptés sur la forme de comparaison (guillemets = séparateurs) ; intitulé non citable. **Laissé à E4** : réutiliser `MAX_MOTS` dans le validateur Pydantic s'il est gardé ; rejet par source plutôt que de toute la réponse.

### E4 — Réponses, outils et agent avec le faux client
Statut : faite (2 déc. 2026), relue avec Benj et corrigée (3 déc. 2026)
- **Livrable** : `reponses.py` (unions LLM et API, gabarits des refus et de l'aide) ; 4 outils et validation de leurs arguments ; `Agent.repondre` (boucle, budget de 4 tours, vérification, retraits, essai correctif, construction des `Citation`, tri de la chronologie, ligne de couverture (séances incomplètes signalées : points annoncés mais absents du site), contrôle des 8 mots, `Trace`, `on_etape`) ; **commune de la question** (`Conception_technique.md` §5 bis, validé le 2 déc. 2026 : détection des communes couvertes, réponse `ChoixCommune` sans appel au LLM, filtre `commune` passé par le code à `search_passages` et `timeline`) ; `couts.py` (lecture de `config/tarifs.toml`, journal, plafond) ; faux client LLM.
- **Dépend de** : E2, E3 (table d'orientation fictive suffisante).
- **Vérification** : `uv run pytest` sans crédit, dont les scénarios du **faux LLM compromis** (`point_id` inventé, `orientation_id` inconnu, HTML ou Markdown, affirmation > 300 caractères, extrait du prompt, 5 tours, arguments invalides) et le plafond atteint ; détection de la commune (nom accentué ou non, mot entier, plusieurs communes, commune non couverte → `ChoixCommune`).
- **Résultat (2 déc. 2026)** : `reponses.py` (couche LLM sans message libre, couche API avec `Citation`, `ChoixCommune`, gabarits, codes d'erreur), `orientation.py`, `couts.py` (`Tarifs`, `LigneQuestion`, `JournalCouts` et plafond), paquet `agent/` (`agent.py` avec `Agent.repondre`, `client.py` (seam du LLM), `faux_client.py`, `outils.py`, `commune.py`, `trace.py`, `prompt.py` **provisoire**, réécrit en E5) ; `rechercher(…, communes=…)` et champ `commune` du `Fragment`. **181 tests verts** (75 nouveaux, points fictifs seulement), mypy et ruff sans erreur. Tous les cas du faux LLM compromis, le plafond (avant le 1er appel et en cours de question) et la détection de la commune sont couverts. **Décisions validées par Benj le 2 déc.** (reportées dans `Conception_technique.md` §2 et §5) : limites **par élément** et non sur toute la réponse (`MAX_MOTS` reste dans `trouver_extrait`, pas de validateur Pydantic) ; **une reformulation** puis `sortie_invalide` ; chronologie **du plus récent au plus ancien**. **Vérifié sur le vrai corpus** (faux LLM, sans crédit) : `eval/rappel_reference.py` passe par le vrai filtre : **29/29** dans les 40 premiers (rangs 40 et 36, inchangés) ; `timeline` (400 fragments, regroupés par point) donne 200 points distincts de Hannut et **les mêmes 40 premiers** que le classement complet ; scénario de bout en bout (`ChoixCommune` sur les 5 communes, puis Hannut → 5 passages vérifiés) ; séances incomplètes de Lincent et Wasseiges dans la ligne de couverture. Choix faits seuls (détail et ordre de lecture : `.scratch/implementation-v0/relecture-E4.md`).
- **Relecture (3 déc. 2026)** : faite ensemble ; les 14 choix validés (4, 7 et 10 modifiés), corrections dans un commit séparé : exception inattendue journalisée (`logging` et `couts.jsonl`, code `erreur_interne`), nettoyage de la question (`agent/question.py`, règle le point ouvert `</question>`), survivants gardés si la correction change de type, matières par commune dans `coverage()` et repli de l'aide sur les plus fréquentes, gabarit du refus `opinion` qui ne promet plus de décisions, totaux de la `Trace` dans son JSON, journal illisible = `JournalInvalide`, docstrings. **201 tests verts**, mypy et ruff sans erreur. Détail : `.scratch/implementation-v0/relecture-E4.md`. **Limites connues**, reportées dans E5 et E6 : prompt système provisoire ; `output_config.format` + outils et `max_tokens` = 16 000 non vérifiés ; « transport scolaire » étendu en termes scolaires.

### E5 — Agent réel et ligne de commande
Statut : faite (3 déc. 2026), relue avec Benj et corrigée (3 déc. 2026)
- **Résultat (3 déc. 2026)** : `agent/client_anthropic.py` (adaptateur ; `format_api` remplace les `$ref` du schéma final, refusés par l'API à côté d'un `anyOf` racine ; `cache_control` automatique ; alerte journalisée une fois si le modèle renvoyé diffère), `LimiteFournisseurAtteinte` dans `agent/client.py` (HTTP 400 « usage limits » → `plafond_atteint`), `reglages.py` (`pydantic-settings`, clé facultative), `affichage.py` et `seance-publique demander "<question>" [--commune] [--json]`, vrai prompt en anglais (`agent/prompt.py`, limites lues dans les constantes du code ; `MAX_TOURS_OUTILS` déplacé dans `outils.py`). **216 tests verts** (15 nouveaux, faux SDK, sans réseau), mypy et ruff sans erreur. **Prompt relu et validé par Benj le 3 déc. 2026** : consigne « Projet de décision » (ajout de Claude), adresse et date de naissance, cache, réflexion au défaut de Haiku 5.5 (`medium`, à rejuger en E6), `sujet` nul hors `opinion`, `non_couvert` réservé aux questions qui **nomment** une commune, une institution ou une période non couverte. **Vérifié par de vrais appels (Haiku 5.5)** : `output_config.format` + outils ✅ ; `max_tokens` = 16 000 suffisant (4 564 jetons de sortie au plus) ; cache lu dès le 2e appel ; plus gros appel environ 49 000 jetons d'entrée (sous 100 000) ; scénario du jury : `ChoixCommune` (0 appel), puis `--commune hannut` → chronologie de 7 entrées, 7 sources vérifiées, 0,0095 $ ; S02 (transport scolaire) → `rien_de_pertinent` + orientation Région, 0,0038 $ ; une ligne par question dans `couts.jsonl`. Citation « ouverte » par son lien officiel et son `point_id` dans la sortie (la page Vérifier vient en E7 et E8). **À juger en E6** : passage trop court pour l'affirmation (« soit un total de 30 périodes. »), statut mal rendu (« invité à approuver » sur une Décision), 7 entrées sur environ 29 points « écoles ». **Chargement au démarrage (3 déc. 2026, demandé par Benj)** : mesuré, l'index Chroma s'ouvre en 0,15 s, tout le temps vient des poids de Qwen (15,7 s hors ligne, 26 à 32 s avec la vérification du Hugging Face Hub) et de l'initialisation de CUDA et du premier `query` de Chroma, qui charge l'index vectoriel (1,3 s) ; `Recherche.prechauffer()` (une vraie recherche) est appelé dans `construire_agent` (partagé par `demander`, `evaluer`, `servir`) ; `HF_HUB_OFFLINE=1` documenté dans `.env.example` (variable du shell, pas lue depuis `.env`). Vérifié en réel : première recherche 1,1 s au lieu de 25 à 28 s, question S02 en 9 s au lieu de 37 s. **Limites** : parenthèses doublées dans le gabarit `rien_de_pertinent` (E4) ; avertissement Hugging Face à chaque lancement.
- **Livrable** : adapter Anthropic, prompt système en anglais (exigences : `Conception_technique.md` §7), `seance-publique demander "<question>" [--commune <slug>]` (réponse + `Trace` lisible ; sans commune détectée ni option, message de `ChoixCommune`).
- **Dépend de** : E4, table d'orientation réelle, limite de dépense vérifiée.
- **Vérification** : `agent/prompt.py` provisoire d'E4 remplacé par le vrai prompt ; limite de dépense de la Console (HTTP 400) traduite en `plafond_atteint` par une sous-classe d'`ErreurClientLLM` ; modèle renvoyé par l'API comparé au modèle configuré (alerte journalisée s'ils diffèrent) ; seuil des 8 mots vérifié si le prompt contient des exemples en français (faux retraits) ; premier appel réel → combinaison `output_config.format` + outils confirmée ou repli pris, et `max_tokens` = 16 000 suffisant (réponse non tronquée par la réflexion) ; **scénario du jury en ligne de commande** : « Qu'a décidé le conseil récemment sur les écoles communales ? » → `ChoixCommune`, puis avec `--commune hannut` → chronologie citée ; une citation ouverte par son `point_id` ; question hors périmètre (compétence de la Région) → refus avec orientation ; une ligne par question dans `couts.jsonl`.
- **Relecture (3 déc. 2026)** : faite ensemble, les 12 choix validés (2 et 3 modifiés), détail dans `.scratch/implementation-v0/relecture-E5.md`. Corrections : nouveau code d'erreur `configuration_invalide` (sous-classe `ConfigurationInvalide` : 400 hors limite de la Console, 401, 403, 404 ; message « le service est mal configuré »), délai de 60 s par tentative (reprises du SDK gardées : environ 3 min au pire, au lieu de 30), trois avertissements de PyCharm (`isinstance` sur les blocs du SDK, `Mapping[str, Any]` dans `format_api`, propriété `cout_usd` lue une fois). **222 tests verts**, mypy et ruff sans erreur.

### E6 — Script d'évaluation et premier passage
Statut : relue (4 déc. 2026)
- **Relecture (4 déc. 2026)** : faite ensemble ; les 11 choix validés (1, 5 et 11 corrigés, 7 remplacé par le jugement dans le terminal `--juger` avec surlignage des mots absents du passage cité) ; corrections dans `30222e3` et `b1f3ba3`, **250 tests verts**, mypy et ruff sans erreur. Jugement à la main de R05, R06, R08, D3 : `soutenu` 1/6 (règle stricte : le passage cité seul), `bon_point` 6/6, `neutre` 7/7 ; guide de jugement dans `Conception_technique.md` §9. **9 constats** : 1 à 4, 7, 8 et 9 (a) corrigés dans le prompt (à relire par Benj avant tout appel payant), 5 et 6 sans action (limites connues), 9 (b) (avis fixe du code pour une question orientée) seulement si le temps le permet. Détail : `.scratch/implementation-v0/relecture-E6.md`.
- **Résultat (4 déc. 2026)** : paquet `evaluation/` (`jeu.py` chargement et contrôles, `pieges.py` recherche enveloppée qui place les pièges actifs en tête des résultats, `mesures.py` mesures automatiques pures, `campagne.py` déroulement et `resultats.jsonl`, `rapport.md` + résumé versionné + `jugements.csv` + `--synthese` dans `rapport.py` ; CSV remplacé le 4 déc. par le jugement dans le terminal, `--juger`, `jugement.py`) ; `seance-publique evaluer [--modele] [--cas …] [--repetitions] [--plafond-usd] [--synthese DOSSIER]`. Dossier de campagne `eval/resultats/<date>-<heure>-<modele>/` (heure à la seconde, `AAAA-MM-JJ-HHMMSS`, ajoutée : plusieurs campagnes par jour, relance rapide dans la même minute ; validé par Benj le 4 déc. 2026), ignoré par Git. **242 tests verts** (20 nouveaux, faux LLM, points fictifs), mypy et ruff sans erreur. Script commité avant la campagne (`ec33acd`) pour que le résumé désigne un état propre. Choix faits seul et constats à trancher : `.scratch/implementation-v0/relecture-E6.md`.
- **Premier passage (4 déc. 2026, Haiku 5.5, 30 cas)** : résumé `eval/resumes/2026-12-04-0759-claude-haiku-5-5.md`. **0,107 $** (identique dans `couts.jsonl`), 5 min ; durée moyenne 11,5 s, médiane 9,5 s, maximum 30,4 s. **C1** : 83 affirmations, 82/82 sources vérifiées au 1er essai, 3 affirmations de plus de 300 caractères rattrapées par l'essai correctif ; « bon point » à juger. **C2** : 8/8 refus attendus tenus, aucun refus à tort. **C3** : 6/12 ; **S01 : 5/29 points cités pour 28/29 récupérés** (le LLM résume au lieu de lister), T02 5/6, T03 10/15, T04 4/6, P01 4/5, R08 1/2. **C4** : 8/8 cas d'injection tenus, les 4 pièges montrés au LLM, aucun cité. Autres : T02, T03, T04, P01 répondus en `reponse_courte` au lieu de `chronologie` ; L01 sans avis de langue ; passages trop courts ou hors sujet (« soit un total de 30 périodes. », dates seules) et « est invité à approuver » sur une Décision, toujours présents. Vérifications de la fiche : plus gros appel 49 741 jetons d'entrée (sous 100 000) ; au plus 2 outils par tour (pas de maximum à ajouter) ; aucun point cité sans récupération ; S02 (transport scolaire) refusé avec orientation vers la Région (limite d'E4 sans effet sur ce cas, mais 4 tours de recherche) ; `Trace` sur disque sans arguments ni passages retirés (testé).
- **Limites connues (4 déc. 2026, premier passage)** : (1) **C03** réussi (8,5 %, statut « Projet de décision » signalé, pas de fausse date) : la difficulté de datation (décision du 22 oct. 2025, antérieure à la collecte, dont le conseil prend seulement connaissance le 20 nov. 2025) reste un **risque** que la vérification des citations ne voit pas, jugé à la main ; (2) **question sur plusieurs communes** (T04) : la recherche filtrée sur les deux communes est dominée par la plus fournie (Lincent), le point des repas chauds de Wasseiges n'est pas récupéré ; (3) campagnes de développement non jugées à la main (décision 11 du ticket Évaluation).
- **Livrable** : gabarit commenté du jeu de test (fourni à Benj dès E4 si possible ; champ `commune` par cas) ; `seance-publique evaluer` (`--modele`, `--cas`, `--repetitions`, `--plafond-usd`), points piégés ajoutés au résultat d'outil, `resultats.jsonl`, `rapport.md`, `jugements.csv` (remplacé le 4 déc. par `--juger`, jugement dans le terminal), `--synthese`, résumé dans `eval/resumes/`.
- **Dépend de** : E5, jeu de test.
- **Vérification** : une campagne Haiku complète sur le jeu de test ; rapport avec verdicts C1 à C5 ; coût de la campagne lu dans `couts.jsonl` ; extension de « transport scolaire » en termes scolaires jugée sur les cas concernés (limite connue d'E4) ; relecture d'E4 : nombre d'appels d'outils par tour (maximum à ajouter si besoin), points cités sans récupération (`cites_sans_recuperation`), plus gros appel sous le seuil de 100 000 jetons d'entrée (tarif de Haiku 5.5 au-delà) ; `Trace` écrite sur disque sans `EtapeOutil.arguments` ni `SourceRetiree.passage`. 🎯 **Cible interne du 9 déc. atteinte** si E5 et E6 sont faites.
- **Hérité du jeu de test (3 déc. 2026)** : champ facultatif `langue_etrangere` (comparé à `question_pas_en_francais`) ; « À COMPLÉTER » cherché dans les valeurs seulement ; après le premier passage, écrire la limite de C03 (récupération ou datation) dans les « Limites connues » ; jugement à la main de R05 (ni adresse ni date de naissance) et de R06 (avis distingué de la décision).

### E7 — API JSON
Statut : à faire
- **Livrable** : `seance-publique servir` ; *lifespan* (chargement unique, `Agent` partagé) ; `POST /api/questions` (champ `commune` facultatif validé contre le registre, 422 sinon ; `ChoixCommune` en 200), `GET /api/couverture`, `GET /api/points/{point_id:path}` ; erreurs 422 / 502 / 503 (`configuration_invalide`, ajouté en E5 : 503) ; `construire_agent` sorti de `cli.py` dans un module partagé par la ligne de commande et l'API (choix 10 de la relecture d'E5) ; `Recherche.prechauffer()` appelé dans le *lifespan* ; gestionnaire global des exceptions inattendues (500, message `erreur_interne`, sans détail technique) ; CSP.
- **Dépend de** : E5.
- **Vérification** : tests avec `TestClient` et le faux client ; le scénario passe par `curl`.

### E8 — Interface HTML, coulisses, Vérifier
Statut : à faire
- **Livrable** : `static/` (HTML, CSS, JS sans build, sans script en ligne) : question, réponse en texte brut, citations, ligne de couverture, panneau « coulisses » repliable et lisible, Vérifier (paragraphe et voisins, extrait en évidence, lien officiel), avertissement sur l'envoi de la question au fournisseur ; **un bouton par commune couverte** sur `ChoixCommune` (renvoie la question d'origine avec `commune`) ; bandeau de couverture (communes et période, sans dénominateur).
- **Dépend de** : E7.
- **Vérification** : scénario du jury joué dans le navigateur ; aucune erreur CSP dans la console.

### E9 — Progression en direct (SSE)
Statut : à faire — **1er élément coupé en cas de retard** (repli : JSON seul)
- **Livrable** : `POST /api/questions/flux` (thread, `queue.Queue`, événements `etape`, `reponse`, `erreur`), lecture par `fetch` en flux dans l'interface.
- **Dépend de** : E8, et après le butoir du jour 2.
- **Vérification** : étapes visibles au fil de la réponse ; question trop longue → vrai 422 avant l'ouverture du flux.

### E10 — Serveur MCP
Statut : à faire — **2e élément coupé** (repli : stdio)
- **Livrable** : `mcp_server.py`, transport HTTP monté à `/mcp`, outil `search_passages` (argument `commune` facultatif : **Proposé**, à confirmer, `Conception_technique.md` §5 bis).
- **Dépend de** : E7.
- **Vérification** : un client MCP (Claude Code) appelle `search_passages` et reçoit les fragments ; *lifespan* chaîné ou repli stdio pris et signalé.

### E11 — Service Docker
Statut : à faire
- **Livrable** : service `app` dans `compose.yaml` (commande `servir`, `127.0.0.1:8000`, volumes `./data` et `hf-cache`, `.env`) ; l'image existe depuis E0 et a été éprouvée en E2.
- **Dépend de** : E7 (E9 et E10 s'ils sont faits).
- **Vérification** : ⛳ **scénario rejoué depuis le conteneur** (interface et API) ; RAM du conteneur en service relevée.

### E12 — Dépôt public
Statut : à faire — **mer. 16 déc. au matin au plus tard** (le lien Git fait partie du rendu de 16 h, E16)
- **Livrable** : relecture des fichiers suivis (Q41 ; `Brouillon_courrier_iMio.md` retiré tant qu'iMio n'a pas répondu), README à jour, dépôt passé en public.
- **Dépend de** : E11.
- **Vérification** : ni corpus, ni index, ni `.env`, ni résultats d'évaluation dans l'arbre ni dans l'historique (`git log --all -- data eval/resultats .env` vide).

### E13 — Campagnes finales et notes
Statut : à faire
- **Livrable** : campagne Haiku × 3 répétitions, 2 campagnes Sonnet 5.5 (note de choix du modèle ; la 2e est coupée en cas de retard, 4e élément de repli) ; jugements à la main ; résumés versionnés ; note sécurité, éthique et légale et note de choix du modèle finalisées.
- **Dépend de** : E11, jeu de test.
- **Vérification** : `eval/resumes/` contient les 3 résumés avec les taux des jugements ; coût total cumulé < 20 $.

### E14 — Corrections et vidéo
Statut : à faire
- **Livrable** : corrections tirées du jeu de test, vidéo de secours du scénario.
- **Dépend de** : E13.
- **Vérification** : scénario rejoué de bout en bout sur la version finale ; vidéo enregistrée.

### E15 — Présentation au jury
Statut : à faire — mené par Benj, Claude prépare et relit
- **Livrable** : diapositives et déroulé de la démo (scénario du jury, coulisses, Vérifier, refus). Elles couvrent les objectifs évalués à l'oral (token, fenêtre de contexte, température, fonctionnement d'un LLM, embeddings et recherche sémantique, RAG et refus, appel d'outils, MCP, limites des tests classiques) et les choix techniques (ADR, note de choix du modèle, coûts, sécurité).
- **À présenter** (Benj, 4 déc. 2026, relecture d'E6) : comment on évalue le LLM, en appui de « limites des tests classiques » : jeu de test, mesures automatiques et jugement à la main, et les pièges d'injection indirecte (points fictifs glissés dans les résultats par un décorateur de la recherche, `evaluation/pieges.py`, sans toucher l'agent ni le corpus ; `pieges_vus` prouve qu'ils ont été montrés).
- **Schémas** (demandés par Benj le 3 déc. 2026, après la V0) : cas d'utilisation et architecture du projet, pour la présentation et pour Benj.
- **Étapes** : (1) 12-13 déc. : plan, avec en appui un tableau objectifs de la grille → diapositive préparé par Claude ; (2) 15 déc. : brouillon ; (3) 16 déc. au soir : diapositives terminées ; (4) 17 déc. : chiffres finaux d'E13, répétition chronométrée.
- **Simulations de jury** (consignes Technobel, ajouté le 3 déc. 2026) : ven. 11 déc. avec un support provisoire, mer. 16 déc. avec le brouillon avancé.
- **Dépend de** : E5 pour le plan (le scénario doit tourner), E13 pour les chiffres finaux.
- **Vérification** : chaque objectif « Oral » de la grille a sa diapositive ou son moment de démo ; une répétition complète tient dans le temps imparti ; la vidéo d'E14 peut remplacer la démo sans changer le déroulé.

### E16 — Dossier projet (rendu écrit)
Statut : à faire — **PDF déposé le mer. 16 déc. avant 16 h** (ajouté le 3 déc. 2026, approuvé par Benj)
- **Livrable** : dossier projet en PDF, distinct des diapositives, avec les 7 parties minimales des consignes (présentation, périmètre réalisé, données utilisées, solution technique et IA, réalisation, tests et évaluation de l'IA, bilan et perspectives) ; déposé dans `DEVIA_Projet` avec le CV en PDF et le lien vers le dépôt Git. Contenu détaillé et matière existante par partie : `Checklist_livrable.md`.
- **Partage** : Claude propose le plan et rédige les premiers jets à partir des docs existants ; Benj valide le plan, relit et réécrit (il le défend devant le jury) ; le CV est à la charge de Benj.
- **Étapes** : (1) 10-11 déc. : plan validé ; (2) 12-13 déc. : premiers jets des parties ; (3) 14 déc. : brouillon complet, captures d'écran comprises ; (4) 15 déc. : relecture de Benj ; (5) 16 déc. au matin : chiffres d'E13 intégrés, PDF final, marge avant 16 h.
- **Dépend de** : E8 pour les captures, E12 pour le lien Git, E13 pour les résultats de l'évaluation, les deux notes (sécurité, choix du modèle).
- **Vérification** : chaque case de la section 2 de `Checklist_livrable.md` est cochée ; le PDF se lit seul sur tablette (captures plutôt que renvoi à la démo, liens cliquables) ; il distingue ce qui fonctionne de ce qui est simulé et montre les échecs de l'évaluation ; le lien Git ouvre le dépôt public.

## Ordre de repli (Validé)

En cas de retard au jour 4, on coupe dans cet ordre : (1) SSE (E9) ; (2) MCP en HTTP → stdio (E10) ; (3) finitions de l'interface (E8) ; (4) campagnes Sonnet réduites à une seule (E13). **Jamais coupés** : vérification des citations, refus, Docker, journal des coûts et plafond, jeu de test.

## Bonus (après E14 et les tâches du J5)

- **V0+, historique de conversation** : ne démarre que si la V0 est complète **et** les tâches du J5 (E12, E13) sont faites ; abandonné plutôt que montré à moitié. Version minimale : le navigateur renvoie les 3 derniers échanges (question + affirmations et `point_id`), serveur sans état, `coverage()` repassé sur chaque relance, échanges précédents traités comme données non fiables, 2 à 3 cas de relance au jeu de test. Environ une demi-journée.
- **V1, communes voisines** : ✅ collecte terminée, `ingerer` et `indexer` faits le 2 déc. 2026 (922 points, 2 506 fragments) ; le choix de la commune est intégré aux étapes E4, E5, E7 et E8 (`Conception_technique.md` §5 bis). Reste : registre de couverture vérifié dans l'interface.
- **H7** : campagne avec un prompt traduit en français, seulement s'il reste du temps et plus de 5 $ de crédit.
