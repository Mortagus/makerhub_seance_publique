# Séance publique

Chatbot qui répond aux questions des citoyens sur les décisions des conseils communaux belges, en citant le passage officiel exact, ou qui refuse explicitement quand l'information n'est pas dans les documents. Projet de formation (Masterbadge Hardskills Dev IA, Technobel), en cours d'implémentation.

## Lancer la collecte des pages

**Sur un serveur, avec Docker : suivre [`docs/Guide_collecte_serveur.md`](docs/Guide_collecte_serveur.md).**

En local (projet [`uv`](https://docs.astral.sh/uv/)) :

```bash
uv run python scripts/collect_deliberations.py --help
uv run pytest
```

Le site demande 120 s entre deux requêtes : jamais deux collectes en même temps, même sur deux machines. Le corpus collecté (`data/`) n'est jamais versionné ni redistribué.

## Application (en cours de développement)

Python 3.14, sur le poste avec le GPU (torch CUDA) :

```bash
uv sync --group app --group gpu
uv run seance-publique --help
```

Copier `.env.example` en `.env` pour la configuration (clé API, modèle, plafond de dépense).

### Avec Docker (processeur seul)

Le service `app` de `compose.yaml` sert l'interface, l'API et le serveur MCP sur http://127.0.0.1:8000 (accessible depuis ce poste seulement). Il lit le corpus et l'index dans `./data` : ils doivent déjà exister (construits avec `ingerer` et `indexer`, de préférence sur un poste avec GPU ; l'indexation sur processeur prend environ une heure).

```bash
docker compose up -d --build app      # premier démarrage : télécharge le modèle d'embeddings (environ 1,2 Go) dans le volume hf-cache
docker compose logs -f app            # « Application startup complete » : prêt
HF_HUB_OFFLINE=1 docker compose up -d app   # démarrages suivants : sans interroger Hugging Face
docker compose stop app
```

Le service est dans le profil `app` : un simple `docker compose up` ne lance que la collecte, et `docker compose down` ne l'arrête pas (utiliser `docker compose stop app` ou `docker compose --profile app down`). Prévoir environ 3,5 Go de mémoire pour le conteneur.

## Documentation

- Périmètre de la première version : [`docs/Cadrage_V0.md`](docs/Cadrage_V0.md)
- Vision complète : [`docs/OnePager_projet.md`](docs/OnePager_projet.md)
- Choix techniques et conventions : [`docs/Contexte_technique_et_conventions.md`](docs/Contexte_technique_et_conventions.md)
