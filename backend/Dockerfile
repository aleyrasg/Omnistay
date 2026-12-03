# Una sola imagen para la API, el worker y Celery Beat; cambia solo el comando.
# Se construye para linux/arm64 (VM de pruebas en Oracle) y linux/amd64 (producción).
FROM python:3.12-slim

ARG INSTALL_ML=false
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 PIP_NO_CACHE_DIR=1

WORKDIR /app
COPY pyproject.toml ./
COPY app ./app
RUN if [ "$INSTALL_ML" = "true" ]; then pip install ".[ml]"; else pip install .; fi

COPY alembic.ini ./
COPY migrations ./migrations

RUN useradd --create-home omnistay
USER omnistay

EXPOSE 8000
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000", "--workers", "2", "--proxy-headers"]
