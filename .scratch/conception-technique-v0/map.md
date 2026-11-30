# Carte : conception technique de la V0

Label: wayfinder:map
Créée le 19 nov. 2026. Tickets : `issues/NN-<slug>.md` (lignes `Type:`, `Status:`, `Blocked by:`).

## Destination

`docs/Conception_technique.md` rédigé, chaque décision marquée Validé (ADR pour celles difficiles à défaire), et **plan jour par jour approuvé explicitement par Benj** (préalables, 10 au 17 déc., points de contrôle du 11 et du 15). Phases 3 et 4 de `~/.ai-context/project-start.md`. Le découpage en tickets d'implémentation (`to-tickets`) est le passage de relais, hors carte.

## Notes

- **Échéances** : carte close au plus tard le **sam. 5 déc. 2026** ; ticket « Conception de la collecte » clos **avant le 28 nov.** (collecte lancée au plus tard le 1er déc.).
- **Exception assumée à « planifier, pas faire »** : le ticket « Écrire et lancer la collecte de Hannut » (type task) exécute, car la collecte est un préalable validé (Q32) et le prototype de recherche a besoin du vrai corpus.
- **Contraintes** :
  - Fournisseur LLM : **Anthropic seul** (compte fourni par la formation), environ **25 $ de crédit** valable jusqu'en 2027, à traiter comme plafond pour tout le projet (développement, évaluation, démo). La note de choix du modèle compare les modèles Anthropic par mesure ; les autres modèles du marché sont décrits sur documentation (objectif de niveau 2).
  - Anthropic ne propose pas d'embeddings : le modèle d'embeddings est local ou d'un autre fournisseur (candidats établis par « Choix du LLM et du modèle d'embeddings », choix tranché le 30 nov. 2026 par « Recherche : découpage pour l'index, sémantique ou hybride » : Qwen3-Embedding-0.6B en local). Machine : WSL avec 7 Go de RAM, RTX 4060 (8 Go), `uv`, Docker. **Python 3.14** pour le projet (tranché le 30 nov. 2026 par « Évaluation » ; le 3.10 de WSL n'est que le Python système, 3.15 bloqué par onnxruntime).
  - **Pas de framework d'agent** : boucle écrite à la main avec le SDK Anthropic et Pydantic (validé le 19 nov. 2026).
  - Périmètre figé : `docs/Cadrage_V0.md`. Vocabulaire : `GLOSSARY.md` (Point, Passage, Citation…).
- **Skills** : `codebase-design` pour les tickets d'architecture (agent, outils, modules) ; `owasp-llm-security-review` (mode conception) pour l'injection et la vérification des citations ; `data-privacy-review` pour l'envoi des textes au LLM.
- **Recherche** : branches locales `research/<nom>`, jamais poussées ni fusionnées (seul `main` va sur le dépôt distant).
- **Sortie** : décisions consolidées en fin de carte dans `docs/Conception_technique.md` (français, Validé / Proposé / Ouvert).

## Decisions so far

<!-- une ligne par ticket clos : [titre](issues/NN-slug.md) : résumé -->

- [Choix du LLM et du modèle d'embeddings (faits)](issues/04-choix-llm-embeddings.md) : Haiku 5.5 environ 20 fois moins cher que Sonnet 5.5, les deux tiennent dans 25 $ pour les campagnes d'évaluation ; embeddings locaux candidats Qwen3-Embedding-0.6B, bge-m3, e5-large-instruct ; Voyage par API possible mais avec une réserve sur l'usage des données.
- [ChromaDB en local : recherche hybride possible ?](issues/05-chromadb-hybride.md) : non en natif (réservé à Chroma Cloud) ; en local, recherche dense, filtres et sous-chaînes ; vrai hybride possible avec `bm25s` + fusion RRF (nouvelle dépendance) ; dates à stocker en entier.
- [Conception de la collecte](issues/01-conception-collecte.md) : HTML brut et journal JSONL, ingestion séparée (ADR 0001) ; découverte par la 1re page du listing puis les liens « Suivant » des points, sans pagination `b_start` ; environ 330 requêtes, 11 h ; essai sur le 22 janv. 2026 d'abord.
- [Modèle de données : Séance, Point, Passage, Citation, réponse structurée](issues/03-modele-donnees.md) : statut sur la séance ; texte en paragraphes normalisés a minima (référence mot pour mot), exposé calculé ; corpus en JSONL chargé en mémoire, ChromaDB index dérivé ; le LLM ne renvoie que `point_id` + passage, l'application construit la Citation (avec statut) ; union discriminée à 4 variantes en deux couches (LLM, API).
- [Vérification des citations mot pour mot](issues/06-verification-citations.md) : sous-chaîne exacte sur une forme de comparaison (espaces, apostrophes, guillemets, tirets unifiés, minuscules), extrait affiché pris dans le corpus ; extrait continu, 80 mots au plus ; retrait des sources et affirmations non vérifiées, un seul essai correctif, sinon refus `citation_non_verifiee` ; fonction pure `trouver_extrait`, soutien jugé à la main.
- [Agent et ses 4 outils minces](issues/08-agent-outils.md) : outils minces sans LLM, un seul rédacteur ; réponse finale par `output_config.format` sur l'union puis Pydantic ; 4 tours avec outils au plus ; `search_passages`, `timeline`, `orientation_table`, `coverage` sur un module `rechercher` partagé avec MCP ; table et registre en JSON (registre en partie calculé) ; `Agent.repondre -> (réponse, Trace)` avec faux client LLM pour les tests ; sans historique en V0 (bonus V0+).
- [Écrire et lancer la collecte de Hannut](issues/02-collecte-hannut.md) : collecte terminée le 23 nov. 2026, 11 séances et 317 points sur 317, 330 requêtes en 200, 3 erreurs réseau rattrapées, aucun 429 ni 403 ; corpus dans `data/raw/deliberations/hannut/`.
- [Défenses contre l'injection](issues/10-defenses-injection.md) : séparation par les rôles de l'API (question en `<question>`, résultats d'outils en JSON = données) ; refus et aide composés par le code depuis `motif` / `orientation_id` ; affirmations ≤ 300 caractères ; rendu en texte brut, liens construits par l'application, CSP ; limites d'entrée ; prompt public mais non divulgué (consigne + contrôle de 8 mots) ; pas de filtre du corpus (vulnérabilité documentée) ; 7 cas d'injection avec points piégés ajoutés au résultat d'outil, jeton témoin, faux LLM compromis.
- [Recherche : découpage pour l'index, sémantique ou hybride](issues/07-prototype-recherche.md) : liste de référence validée (29 obligatoires dont l'Académie et l'ATL, 8 bonus) ; Qwen3-Embedding-0.6B local, fragments d'environ 300 mots avec intitulé en tête, recherche dense seule (RRF en correctif), expansion de requête écrite à la main (« école » → ATL…) décisive ; `timeline` 40 points, `search_passages` k = 8 ; ⚠️ expansion réglée sur la liste de référence.
- [Refus : non couvert, rien de pertinent, personne privée, opinion](issues/09-refus.md) : le LLM décide des refus sémantiques, le code des mécaniques, pas de routeur ; `coverage()` avant recherche, pas de seuil de score, pas de motif `hors_competence` (`orientation_id` sur `non_couvert` / `rien_de_pertinent`) ; ligne de couverture calculée sous chaque réponse ; priorité personne privée > opinion > non couvert > rien ; gabarits en vouvoiement fixés ; autre langue = booléen + phrase fixe ; erreurs techniques ≠ refus ; drapeaux `refus_sans_recherche` / `budget_epuise`.
- [Évaluation : format du jeu de test et script](issues/11-evaluation.md) : `eval/jeu_de_test.toml` + `eval/pieges.toml` validés par Pydantic, 30 cas au plus, sans passages attendus ; rappel des points cités (C3) et récupérés (diagnostic) ; verdict par critère C1 à C5 ; pas de LLM juge, `jugements.csv` pré-rempli + `--synthese` ; résultats hors Git, résumé chiffré versionné ; Haiku par défaut, ~10 $ d'enveloppe ; Python 3.14 pour le projet.
- [Architecture applicative : dépôt, FastAPI, MCP, coûts, Docker](issues/12-architecture-applicative.md) : paquet `src/seance_publique/` (`recherche` et `agent` profonds, `api` / `mcp_server` / `cli` minces), une commande à 5 sous-commandes ; endpoints JSON + flux SSE de la progression (réponse vérifiée d'un bloc), `GET /api/points/…` pour Vérifier ; MCP en HTTP monté dans FastAPI (repli stdio) ; `couts.jsonl` une ligne par question, coûts indicatifs datés, plafond 20 $ vérifié avant chaque appel au LLM, pas de clé Admin ; GPU pour indexer sur le poste, CPU dans le conteneur ; groupes `app` / `cpu` / `gpu` ; Docker à deux cibles, `127.0.0.1:8000`.

- [Plan jour par jour et consolidation](issues/13-plan-jour-par-jour.md) : `docs/Conception_technique.md` (tout Validé sauf H7, Ouvert assumé), ADR 0002 et 0003, `docs/Plan_implementation.md` (E0 à E15) **approuvé par Benj le 30 nov. 2026** ; Q32 révisée, développement dès le 1er déc., cible interne 9 déc., une seule session à la fois, Docker dès E0, présentation en E15.

**Carte close le 30 nov. 2026** : destination atteinte, aucun ticket ouvert. Suite : `docs/Plan_implementation.md`.

## Not yet specified

_(vide depuis le 30 nov. 2026 : le prompt système, dernière zone de brouillard, est traité sans ticket. Ses exigences sont dans `docs/Conception_technique.md` §7, sa rédaction est l'étape E5 de `docs/Plan_implementation.md`.)_

## Out of scope

- Contenu du jeu de test, de la table d'orientation et des notes sécurité / modèle : productions, pas décisions techniques (seuls leurs formats sont dans la carte). Repris comme préalables dans le plan.
- Découpage en tickets d'implémentation (`to-tickets`) : premier acte après la carte.
