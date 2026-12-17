# Shortcuts for the commands used day to day. `make` alone lists them.
#
# Local targets run through uv on the workstation; docker-* targets run the
# `app` service of compose.yaml. Arguments go through variables, for example:
#   make ask Q="Qu'a décidé le conseil sur les écoles ?" COMMUNE=hannut
#   make eval ARGS="--cas S01 R03"

.DEFAULT_GOAL := help
.PHONY: help install test typecheck format lint check serve ask eval deck captures \
        docker-build docker-up docker-logs docker-stop docker-down docker-test docker-shell \
        demo-tunnel

# The embedding model is already in the local cache and in the hf-cache volume:
# skip the Hugging Face Hub check (10 to 15 s per start). On a new machine or an
# empty volume, the first run needs HF_HUB_OFFLINE=0 (make docker-up HF_HUB_OFFLINE=0).
HF_HUB_OFFLINE ?= 1
export HF_HUB_OFFLINE

URL := http://seance.localhost:8000
COMPOSE := docker compose --profile app

help: ## List the targets
	@awk 'BEGIN {FS = ":.*## "} /^[a-z-]+:.*## / {printf "  \033[36m%-13s\033[0m %s\n", $$1, $$2}' $(MAKEFILE_LIST)

# --- Local (uv) ---

install: ## Install the application with CUDA torch (workstation)
	uv sync --group app --group gpu

test: ## Run the test suite (free: fake LLM client, fictitious points)
	uv run pytest

typecheck: ## Check types with mypy
	uv run mypy

format: ## Format the code with ruff
	uv run ruff format

lint: ## Lint the code with ruff
	uv run ruff check

check: format lint typecheck test ## The four checks to pass before each commit

serve: ## Serve the interface, API and MCP server locally
	@echo "$(URL)  (menu Démo : scénarios en un clic)"
	uv run seance-publique servir

ask: ## Ask a question: Q="..." [COMMUNE=hannut] (paid)
	@test -n "$(Q)" || { echo 'Usage : make ask Q="la question" [COMMUNE=hannut]'; exit 1; }
	uv run seance-publique demander "$(Q)" $(if $(COMMUNE),--commune $(COMMUNE))

eval: ## Run the evaluation, ARGS="--cas S01 ..." (paid, about 0.11 $ for all cases)
	uv run seance-publique evaluer $(ARGS)

APPLY_THEME ?= $(firstword $(wildcard $(HOME)/.claude/skills/synced/*/pptx/scripts/apply_theme.js))

deck: ## Build the jury deck into dist/Presentation_jury.pptx
	NODE_PATH=$(HOME)/tools/slides/node_modules PPTX_APPLY_THEME=$(APPLY_THEME) \
		node scripts/build_presentation.js

PUPPETEER_NODE_PATH ?= $(firstword $(wildcard $(HOME)/.nvm/versions/node/*/lib/node_modules/@mermaid-js/mermaid-cli/node_modules))

captures: ## Retake the report and deck screenshots (needs `make serve`; paid, about 0.05 $)
	NODE_PATH=$(PUPPETEER_NODE_PATH) node scripts/capture_screens.js $(URL)

# --- Docker (service app, CPU only) ---

docker-build: ## Build the application image
	$(COMPOSE) build app

docker-up: ## Build and start the application, wait until it answers
	$(COMPOSE) up -d --build app
	@echo "Démarrage (chargement du modèle d'embeddings)..."
	@for i in $$(seq 1 90); do \
		if curl -fs -o /dev/null http://127.0.0.1:8000/api/couverture; then echo "Prêt : $(URL)"; exit 0; fi; \
		sleep 2; \
	done; echo "Pas de réponse après 3 minutes : make docker-logs"; exit 1

docker-logs: ## Follow the application logs
	$(COMPOSE) logs -f app

docker-stop: ## Stop the application (container kept)
	$(COMPOSE) stop app

docker-down: ## Stop and remove the application container (data and hf-cache kept)
	$(COMPOSE) down app

docker-test: docker-build ## Run the test suite inside the application image
	$(COMPOSE) run --rm --no-deps --entrypoint pytest app -p no:cacheprovider

docker-shell: ## Open a shell in a new application container
	$(COMPOSE) run --rm --no-deps --entrypoint bash app

demo-tunnel: docker-up ## Share the app through a Cloudflare quick tunnel, show a QR code and the code map
	scripts/demo_tunnel.sh
