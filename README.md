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

Image Docker de l'application (processeur seul) : `docker build --target app -t seance-publique-app .`. Copier `.env.example` en `.env` pour la configuration (clé API, modèle, plafond de dépense).

## Documentation

- Périmètre de la première version : [`docs/Cadrage_V0.md`](docs/Cadrage_V0.md)
- Vision complète : [`docs/OnePager_projet.md`](docs/OnePager_projet.md)
- Choix techniques et conventions : [`docs/Contexte_technique_et_conventions.md`](docs/Contexte_technique_et_conventions.md)
