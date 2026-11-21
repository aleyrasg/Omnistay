# Imagen ligera de la API: no incluye las librerías de ML (viven en el worker).
FROM python:3.12-slim
COPY --from=ghcr.io/astral-sh/uv:0.5 /uv /bin/uv
WORKDIR /app
ENV UV_COMPILE_BYTECODE=1 UV_LINK_MODE=copy

COPY pyproject.toml uv.lock* ./
COPY packages/db packages/db
COPY apps/api apps/api
# Los demás miembros del workspace deben existir para resolver el lockfile.
COPY packages/ml/pyproject.toml packages/ml/pyproject.toml
COPY packages/synth/pyproject.toml packages/synth/pyproject.toml
COPY apps/worker/pyproject.toml apps/worker/pyproject.toml
RUN uv sync --package omnistay-api --no-dev

ENV PATH="/app/.venv/bin:$PATH"
RUN useradd --create-home app
USER app
EXPOSE 8000
CMD ["uvicorn", "omnistay_api.main:app", "--host", "0.0.0.0", "--port", "8000", "--proxy-headers"]
