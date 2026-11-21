FROM python:3.12-slim
RUN apt-get update && apt-get install -y --no-install-recommends libgomp1 \
    && rm -rf /var/lib/apt/lists/*   # LightGBM requiere OpenMP
COPY --from=ghcr.io/astral-sh/uv:0.5 /uv /bin/uv
WORKDIR /app
ENV UV_COMPILE_BYTECODE=1 UV_LINK_MODE=copy

COPY pyproject.toml uv.lock* ./
COPY packages/db packages/db
COPY packages/ml packages/ml
COPY apps/worker apps/worker
COPY packages/synth/pyproject.toml packages/synth/pyproject.toml
COPY apps/api/pyproject.toml apps/api/pyproject.toml
RUN uv sync --package omnistay-worker --no-dev

ENV PATH="/app/.venv/bin:$PATH"
RUN useradd --create-home app
USER app
CMD ["celery", "-A", "omnistay_worker.celery_app", "worker", "--loglevel=info"]
