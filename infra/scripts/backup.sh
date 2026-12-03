#!/usr/bin/env bash
# Respaldo de PostgreSQL: pg_dump comprimido, copia en R2 y retención de 14 días.
# Uso (en el servidor, desde la raíz del repo): infra/scripts/backup.sh
# En R2 la retención se configura con una regla de ciclo de vida del bucket (14 días).
set -euo pipefail

cd "$(dirname "$0")/.."
set -a; source .env; set +a

BACKUP_DIR="${BACKUP_DIR:-./backups}"
STAMP="$(date +%Y-%m-%d_%H%M)"
FILE="$BACKUP_DIR/omnistay_$STAMP.sql.gz"
mkdir -p "$BACKUP_DIR"

docker compose exec -T postgres pg_dump -U "$POSTGRES_USER" -d "$POSTGRES_DB" --no-owner \
  | gzip > "$FILE"
echo "Respaldo local: $FILE"

if [[ -n "${R2_ACCESS_KEY_ID:-}" ]]; then
  AWS_ACCESS_KEY_ID="$R2_ACCESS_KEY_ID" AWS_SECRET_ACCESS_KEY="$R2_SECRET_ACCESS_KEY" \
    aws s3 cp "$FILE" "s3://$R2_BUCKET/postgres/" --endpoint-url "$R2_ENDPOINT"
  echo "Copiado a R2: s3://$R2_BUCKET/postgres/"
else
  echo "Sin credenciales de R2: el respaldo queda solo en el servidor."
fi

# Retención local: borra los respaldos de este directorio con más de 14 días.
find "$BACKUP_DIR" -maxdepth 1 -name 'omnistay_*.sql.gz' -mtime +14 -delete
