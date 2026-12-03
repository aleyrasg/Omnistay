#!/usr/bin/env bash
# Primer arranque de OmniStay en una computadora de desarrollo.
#
#   ./scripts/setup.sh
#
# 1. Revisa que estén Docker, Node 22+ y (opcional) Python 3.12.
# 2. Crea infra/.env con contraseñas aleatorias y puertos libres (si ya existe, no lo toca).
# 3. Levanta el backend en Docker: Caddy, API, worker, beat, PostgreSQL, Redis y Uptime Kuma.
# 4. Aplica las migraciones y crea un hotel y un usuario de demostración.
# 5. Instala las dependencias del frontend y, si hay Python 3.12, el entorno del backend.
#
# Se puede correr las veces que haga falta: lo que ya está hecho no se repite.
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
ENV_FILE="$ROOT/infra/.env"
COMPOSE=(docker compose -f "$ROOT/infra/docker-compose.yml" -f "$ROOT/infra/docker-compose.dev.yml")
DEMO_EMAIL="gerente@demo.mx"
DEMO_PASSWORD="demo-omnistay"

paso() { printf '\n\033[1;34m==> %s\033[0m\n' "$1"; }
ok() { printf '    \033[32m✓\033[0m %s\n' "$1"; }
aviso() { printf '    \033[33m!\033[0m %s\n' "$1"; }
falla() { printf '\n\033[31m✗ %s\033[0m\n' "$1" >&2; exit 1; }

puerto_ocupado() { (echo >"/dev/tcp/127.0.0.1/$1") >/dev/null 2>&1; }

puerto_libre_desde() {
  local p=$1
  while puerto_ocupado "$p"; do p=$((p + 1)); done
  echo "$p"
}

# Escribe KEY=VALUE en infra/.env (reemplaza la línea si ya existe).
set_env() {
  local key=$1 value=$2 tmp
  tmp="$(mktemp)"
  awk -v k="$key" -v v="$value" -F= '
    $1 == k { print k "=" v; found = 1; next }
    { print }
    END { if (!found) print k "=" v }
  ' "$ENV_FILE" >"$tmp"
  mv "$tmp" "$ENV_FILE"
}

get_env() { grep -E "^$1=" "$ENV_FILE" | head -1 | cut -d= -f2-; }

# ---------------------------------------------------------------------------
paso "Revisando requisitos"

command -v docker >/dev/null || falla "Falta Docker: https://docs.docker.com/get-docker/"
docker info >/dev/null 2>&1 || falla "Docker está instalado pero no está corriendo. Ábrelo y vuelve a intentar."
docker compose version >/dev/null 2>&1 || falla "Falta el plugin 'docker compose' (v2)."
ok "Docker $(docker version --format '{{.Server.Version}}')"

command -v node >/dev/null || falla "Falta Node 22 o más reciente: https://nodejs.org"
NODE_MAJOR="$(node -p 'process.versions.node.split(".")[0]')"
[[ "$NODE_MAJOR" -ge 22 ]] || falla "Se necesita Node 22 o más reciente (tienes $(node -v))."
ok "Node $(node -v)"

PYTHON=""
for cmd in python3.12 python3; do
  if command -v "$cmd" >/dev/null && [[ "$("$cmd" -c 'import sys; print(sys.version_info[:2] == (3, 12))')" == "True" ]]; then
    PYTHON="$cmd"
    break
  fi
done
if [[ -n "$PYTHON" ]]; then
  ok "Python $("$PYTHON" -V | cut -d' ' -f2)"
else
  aviso "No encontré Python 3.12: me salto el entorno local del backend (todo corre en Docker)."
  aviso "Para instalarlo: brew install python@3.12  ·  Ubuntu: sudo apt install python3.12-venv"
fi

# ---------------------------------------------------------------------------
paso "Variables de entorno (infra/.env)"

if [[ -f "$ENV_FILE" ]]; then
  ok "infra/.env ya existe; no lo modifico."
else
  cp "$ROOT/infra/.env.example" "$ENV_FILE"
  DB_PASSWORD="$(openssl rand -hex 16)"
  set_env POSTGRES_PASSWORD "$DB_PASSWORD"
  set_env DATABASE_URL "postgresql+asyncpg://omnistay:${DB_PASSWORD}@postgres:5432/omnistay"
  set_env JWT_SECRET "$(openssl rand -hex 32)"
  for var in POSTGRES_PORT REDIS_PORT API_PORT KUMA_PORT; do
    wanted="$(get_env "$var")"
    free="$(puerto_libre_desde "$wanted")"
    set_env "$var" "$free"
    [[ "$free" == "$wanted" ]] || aviso "El puerto $wanted está ocupado: $var=$free"
  done
  ok "infra/.env creado con contraseñas aleatorias."
fi

for p in 80 443; do
  if puerto_ocupado "$p" && ! "${COMPOSE[@]}" ps --services --status running 2>/dev/null | grep -qx caddy; then
    falla "El puerto $p está ocupado por otro programa y Caddy lo necesita. Ciérralo y vuelve a correr el script."
  fi
done

# ---------------------------------------------------------------------------
paso "Levantando el backend en Docker (la primera vez tarda unos minutos)"

"${COMPOSE[@]}" up -d --build --wait
ok "Contenedores arriba; migraciones aplicadas."

paso "Datos de demostración"
"${COMPOSE[@]}" exec -T api python -m app.seed --email "$DEMO_EMAIL" --password "$DEMO_PASSWORD"

# ---------------------------------------------------------------------------
paso "Frontend (npm)"
(cd "$ROOT/frontend" && npm ci --no-audit --no-fund)
ok "Dependencias del frontend instaladas."

if [[ -n "$PYTHON" ]]; then
  paso "Entorno local del backend (backend/.venv)"
  [[ -d "$ROOT/backend/.venv" ]] || "$PYTHON" -m venv "$ROOT/backend/.venv"
  "$ROOT/backend/.venv/bin/pip" install -q --upgrade pip
  "$ROOT/backend/.venv/bin/pip" install -q -e "$ROOT/backend[dev]"
  ok "backend/.venv listo (ruff, pytest)."
fi

# ---------------------------------------------------------------------------
API_PORT="$(get_env API_PORT)"
KUMA_PORT="$(get_env KUMA_PORT)"
cat <<EOF

$(printf '\033[1;32m')Listo.$(printf '\033[0m')

  API (vía Caddy, HTTPS)   https://localhost/health      (el certificado es local: acéptalo)
  API directa              http://localhost:${API_PORT}/docs
  Uptime Kuma              http://localhost:${KUMA_PORT}
  Usuario de demostración  ${DEMO_EMAIL} / ${DEMO_PASSWORD}

Siguientes pasos:
  cd frontend && npm run dev            # PWA en http://localhost:5173
  docker compose -f infra/docker-compose.yml -f infra/docker-compose.dev.yml logs -f api
  docker compose -f infra/docker-compose.yml -f infra/docker-compose.dev.yml down   # apagar

Guía completa: docs/guia-desarrollo.md
EOF
