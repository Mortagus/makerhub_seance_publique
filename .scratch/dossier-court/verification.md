# Vérification du dossier long contre l'état du projet (14 déc. 2026)

> Fait par Claude, à relire par Benj. Base : `docs/Dossier_projet.md` au commit `3561e8b`. Règle (Benj, 14 déc.) : le projet fait foi, puis le dossier long, puis la version courte ; le deck garde sa propre structure.

## Méthode

Chaque chiffre ou fait vérifiable a été recalculé depuis sa source : `pytest` (lancé, 399 passent en 10,8 s), `data/processed/*` (corpus), `data/index/chroma.sqlite3` (index), `data/raw/deliberations/*/collecte.jsonl` (journal de collecte), constantes du code (`src/`), `config/tarifs.toml`, `data/logs/couts.jsonl` (coûts), `eval/resumes/*` et `eval/resultats/*/resultats.jsonl` (évaluation), `eval/jeu_de_test.toml`, `eval/fiabilite_juge.md`, `docs/adr/`, deux captures relues à l'œil, dépôt public (HTTP 200 sans connexion).

Non revérifiés, faute de source rejouable : 29, 30, 29, 29 entrées aux captures du 11 déc. (script perdu) ; rangs 84, 40, 32 de la recherche hybride (branche de prototype) ; 18 points sur 19 identiques entre PV et portail ; 16 identifiants tronqués ; classement MMTEB ; affirmations juridiques (3.5, déjà signalées comme non validées par un juriste).

## Écarts à corriger

| # | § | Le dossier dit | Le projet dit | Source |
|---|---|---|---|---|
| 1 | 4.2, 6.1 | 398 tests | **399** | `pytest` |
| 2 | 6.1 | API et flux en direct : 33 | **34** (le reste de la répartition est juste) | `pytest --collect-only` |
| 3 | 4.3 | Dépenses totales 7,68 $ | **7,75 $** (campagnes 5,69 + juge 1,63 + interface et API 0,40 + CLI 0,03) ; l'écart vient des captures du 11 déc. ; **à refaire après l'enregistrement de la vidéo**, qui ajoutera quelques centimes | `couts.jsonl` |
| 4 | 4.3 | « 2 centimes pour les plus longues chronologies » | 1,6 centime au plus dans la campagne de référence (2,1 le 7 déc., version précédente) | résumés |
| 5 | 3.3 | 29 Mo de HTML | **27 Mo** (981 fichiers HTML) | `raw/` |
| 6 | 3.3 | « environ 11 heures par commune » | 11 h pour Hannut (333 requêtes) ; 4 h 30 à 6 h 40 pour chaque voisine (134 à 200 requêtes) | `collecte.jsonl` |
| 7 | 3.3 | voisines collectées « pendant plusieurs jours » | **en une seule traite d'environ 22 h** (30 nov. 21 h → 1er déc. 19 h, UTC) | `collecte.jsonl` |
| 8 | 7.1 | « environ 10 heures de collecte par commune », « environ deux jours » | Incohérent avec 3.3 ; mêmes chiffres que #6 et #7 | idem |
| 9 | 6.5 | Familles activées pour S01, T04, L01, P01 | Aussi pour **R01** à deux passages sur trois (« écoles », refus attendu : tenu, sans effet sur la réponse) | résumé `140048` |
| 10 | 2.2, 5.4 | « L'application tourne en local », « pas d'hébergement public » | Juste, mais depuis le 13 déc. un **tunnel temporaire** (`make demo-tunnel`) ouvre la démo au jury depuis un téléphone, le temps de la présentation | `732cb2c` |

## Omissions possibles (à décider)

- **Campagne intermédiaire `132524`** (31 × 3, 0,43 $, après la règle resserrée) : elle a montré que « établissements scolaires » désactivait les familles (P01 #3, T04 #2) ; correction, P01 × 5 (`135330`), puis la référence. Le dossier en parle seulement de façon indirecte (5.2 : « le modèle emploie des synonymes »). Proposition : une phrase dans 6.5 de la version longue, rien dans la courte.
- **Carte du code** (`/carte_du_code.html`, servie depuis le 10 déc.) : absente du dossier. Pour un jury technique, c'est une preuve de maîtrise du code. Proposition : une ligne en 5.3.
- **Makefile** : cité dans le README, pas dans le dossier. Pas nécessaire.

## Vérifié, juste

Corpus : 5 communes, 54 séances, 922 points, du 4 nov. 2025 au 24 nov. 2026, de 4 à 44 points par séance (médiane 14), 8 points annoncés absents (Lincent 1, Wasseiges 7), 7 points masqués dans 3 communes, 2 506 fragments, 989 requêtes. Code : 500 caractères, 4 tours, 8 passages, 40 points, 80 mots, fragments de 300 mots, 8 mots partagés, `MAX_TOKENS` 20 000, plafond 20 $, tarifs Haiku 0,10 / 0,50 et Sonnet 20 fois plus, 17 sujets d'orientation, 7 catégories « non couvert », 5 scénarios de démo, Python 3.14, Qwen3-Embedding-0.6B, `verification.py` environ 100 lignes de code. Évaluation : tableau 6.5 entier (trois colonnes), durées par type (refus 3 s, courte 9 s, chronologie 23 s, maximum 72 s ; 7 déc. : 3, 9, 33, maximum 98), tableau Sonnet de 4.3 et facteur 5 à 14, S01 (5 ; 13, 24, 13 ; 28 × 3), T03 (14, 14, 11), R02, R08, T02, jeu de 31 cas et répartition, 3 `max_entrees`, cinq communes dans les questions, chiffres du juge (calibration, arbitrage, aveugle), 75 lignes sur 442 et sur 525, coût de l'évaluation 7,32 $, campagnes de développement 0,29 $. Captures : coulisses (2 appels, 0,011 $, 58 s) et progression conformes au texte. Dates des ADR. Dépôt public.
