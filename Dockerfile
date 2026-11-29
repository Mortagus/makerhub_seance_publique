# Collection of deliberations.be pages, meant to run unattended for days.
# See docs/Guide_collecte_serveur.md.
FROM ghcr.io/astral-sh/uv:0.13.0-python3.12-trixie-slim

WORKDIR /app
ENV UV_COMPILE_BYTECODE=1 \
    UV_LINK_MODE=copy \
    PYTHONUNBUFFERED=1

# Dependencies first (cached layer), exactly as pinned in uv.lock, no dev tools.
COPY pyproject.toml uv.lock ./
RUN uv sync --frozen --no-dev --no-install-project

COPY scripts/ scripts/

# Data lands in /app/data/raw/deliberations/<commune>/: mount /app/data as a volume.
ENTRYPOINT ["/app/.venv/bin/python", "scripts/collect_deliberations.py"]
CMD ["--help"]
