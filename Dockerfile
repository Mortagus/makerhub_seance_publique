# Two targets, one Python 3.14 base:
#   collecte - unattended collection of deliberations.be (docs/Guide_collecte_serveur.md)
#   app      - the application (CPU only, model weights not embedded)
FROM ghcr.io/astral-sh/uv:0.13.0-python3.14-trixie-slim AS base

WORKDIR /app
ENV UV_COMPILE_BYTECODE=1 \
    UV_LINK_MODE=copy \
    PYTHONUNBUFFERED=1


FROM base AS collecte

# Dependencies first (cached layer), exactly as pinned in uv.lock, no dev tools.
# The uv download cache stays in a build cache mount, out of the image.
COPY pyproject.toml uv.lock ./
RUN --mount=type=cache,target=/root/.cache/uv uv sync --frozen --no-dev --no-install-project

COPY scripts/ scripts/

# Data lands in /app/data/raw/deliberations/<commune>/: mount /app/data as a volume.
ENTRYPOINT ["/app/.venv/bin/python", "scripts/collect_deliberations.py"]
CMD ["--help"]


FROM base AS app

# Dependencies first (cached layer). torch comes from the CPU-only index.
# The dev group (pytest) stays in so the test suite can run in the image.
COPY pyproject.toml uv.lock ./
RUN --mount=type=cache,target=/root/.cache/uv uv sync --frozen --group app --group cpu --no-install-project

COPY src/ src/
COPY config/ config/
COPY scripts/ scripts/
COPY tests/ tests/
RUN --mount=type=cache,target=/root/.cache/uv uv sync --frozen --group app --group cpu

ENV PATH="/app/.venv/bin:$PATH"
EXPOSE 8000
ENTRYPOINT ["seance-publique"]
CMD ["--help"]
