# Séance publique

Chatbot qui répond aux questions des citoyens sur les décisions des conseils communaux belges, en citant le passage officiel exact, ou qui refuse explicitement quand l'information n'est pas dans les documents. Projet de formation (Masterbadge Hardskills Dev IA, Technobel), présenté au jury le 18 décembre 2026.

## Lancer la collecte des pages

**Sur un serveur, avec Docker : suivre [`docs/Guide_collecte_serveur.md`](docs/Guide_collecte_serveur.md).**

En local (projet [`uv`](https://docs.astral.sh/uv/)) :

```bash
uv run python scripts/collect_deliberations.py --help
uv run pytest
```

Le site demande 120 s entre deux requêtes : jamais deux collectes en même temps, même sur deux machines. Le corpus collecté (`data/`) n'est jamais versionné ni redistribué.

## Application

Ce que fait la V0, sur les cinq communes collectées : réponse courte et citée à une question libre (ou refus explicite, avec le niveau de pouvoir compétent quand c'est possible), chronologie des décisions sur un sujet, accès au passage officiel derrière chaque citation, couverture (communes et périodes). Interface HTML, API JSON (documentation sur `/docs`), progression en direct (SSE) et serveur MCP sur `/mcp` (outil `search_passages`).

Python 3.14, sur le poste avec le GPU (torch CUDA) :

```bash
uv sync --group app --group gpu
cp .env.example .env                  # clé API Anthropic, modèle, plafond de dépense
uv run seance-publique ingerer        # HTML brut de data/raw/deliberations → corpus de points
uv run seance-publique indexer        # fragments + index de recherche (GPU s'il est disponible)
uv run seance-publique demander "Qu'a décidé le conseil récemment sur les écoles communales ?" --commune hannut
uv run seance-publique servir         # interface sur http://127.0.0.1:8000 (menu Démo : scénarios en un clic)
```

Le corpus n'est pas dans le dépôt : il faut d'abord collecter les pages (section précédente). Une fois le modèle d'embeddings en cache, `export HF_HUB_OFFLINE=1` évite d'interroger Hugging Face à chaque démarrage.

Qualité et évaluation :

```bash
uv run pytest && uv run mypy && uv run ruff format && uv run ruff check
uv run seance-publique evaluer --help   # jeu de test dans eval/, résumés versionnés dans eval/resumes/ (payant)
```

Les tests automatisés n'utilisent que des points fictifs et un faux client LLM : ils ne coûtent rien et ne demandent pas le corpus.

### Avec Docker (processeur seul)

Le service `app` de `compose.yaml` sert l'interface, l'API et le serveur MCP sur http://127.0.0.1:8000 (accessible depuis ce poste seulement). Il lit le corpus et l'index dans `./data` : ils doivent déjà exister (construits avec `ingerer` et `indexer`, de préférence sur un poste avec GPU ; l'indexation sur processeur prend environ une heure).

```bash
docker compose up -d --build app      # premier démarrage : télécharge le modèle d'embeddings (environ 1,2 Go) dans le volume hf-cache
docker compose logs -f app            # « Application startup complete » : prêt
HF_HUB_OFFLINE=1 docker compose up -d app   # démarrages suivants : sans interroger Hugging Face
docker compose stop app
```

Le service est dans le profil `app` : un simple `docker compose up` ne lance que la collecte, et `docker compose down` ne l'arrête pas (utiliser `docker compose stop app` ou `docker compose --profile app down`). Prévoir environ 3,5 Go de mémoire pour le conteneur.

### Raccourcis (`make`)

Le `Makefile` regroupe les commandes courantes ; `make` seul les liste. Les principales :

```bash
make check                 # format, lint, types, tests : avant chaque commit
make serve                 # interface en local sur http://seance.localhost:8000
make ask Q="Qu'a décidé le conseil sur les écoles ?" COMMUNE=hannut   # payant
make eval ARGS="--cas S01 R03"                                       # payant
make docker-test           # la suite de tests dans l'image de l'application
make docker-up             # construit, démarre et attend que l'application réponde
make docker-stop
```

Le `Makefile` fixe `HF_HUB_OFFLINE=1` : le modèle d'embeddings doit déjà être en cache (en local) ou dans le volume `hf-cache` (Docker). Sur une machine neuve : `make docker-up HF_HUB_OFFLINE=0` au premier démarrage.

## Documentation

- Périmètre de la première version : [`docs/Cadrage_V0.md`](docs/Cadrage_V0.md)
- Vision complète : [`docs/OnePager_projet.md`](docs/OnePager_projet.md)
- Choix techniques et conventions : [`docs/Contexte_technique_et_conventions.md`](docs/Contexte_technique_et_conventions.md)
- Conception technique de la V0 : [`docs/Conception_technique.md`](docs/Conception_technique.md), décisions d'architecture dans [`docs/adr/`](docs/adr/)
- Plan d'implémentation et avancement : [`docs/Plan_implementation.md`](docs/Plan_implementation.md)
- Glossaire : [`GLOSSARY.md`](GLOSSARY.md)
