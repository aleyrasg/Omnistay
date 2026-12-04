#!/usr/bin/env bash
# Lint, formato y pruebas del backend, igual que en CI.
#
#   ./scripts/test-backend.sh            # todo
#   ./scripts/test-backend.sh -k tenant  # argumentos extra van a pytest
#
# Usa backend/.venv si existe (lo crea scripts/setup.sh cuando hay Python 3.12);
# si no, corre todo en un contenedor de Python 3.12.
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"

if [[ -x "$ROOT/backend/.venv/bin/pytest" ]]; then
  cd "$ROOT/backend"
  .venv/bin/ruff check .
  .venv/bin/ruff format --check .
  .venv/bin/pytest "$@"
else
  echo "Sin backend/.venv: corriendo en Docker (python:3.12-slim)…"
  docker run --rm -v "$ROOT/backend:/src:ro" python:3.12-slim sh -c '
    cp -r /src /tmp/backend && cd /tmp/backend &&
    pip install -q --root-user-action=ignore -e ".[dev]" &&
    ruff check . && ruff format --check . && pytest "$@"' sh "$@"
fi
