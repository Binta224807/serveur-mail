#!/usr/bin/env bash
# =============================================================================
# backup.sh — Sauvegarde de la plateforme mail
#   - dump PostgreSQL (pg_dump)
#   - export des données Stalwart (arrêt à froid cohérent + archive volume)
#   - rétention configurable (BACKUP_RETENTION_DAYS)
#
# Usage   : ./infrastructure/backups/backup.sh [dest]
# Cron    : 0 3 * * * /opt/mail-platform/infrastructure/backups/backup.sh /backups
# =============================================================================
set -euo pipefail

cd "$(dirname "$0")/../.."
[ -f .env ] && { set -a; . ./.env; set +a; }

DEST="${1:-${BACKUP_DIR:-./backups-data}}"
STAMP="$(date +%Y%m%d-%H%M%S)"
OUT="${DEST}/${STAMP}"
RETENTION="${BACKUP_RETENTION_DAYS:-14}"

mkdir -p "$OUT"

echo "==> Dump PostgreSQL…"
docker compose exec -T postgres \
  pg_dump -U "${POSTGRES_USER}" "${POSTGRES_DB}" | gzip > "$OUT/postgres.sql.gz"

echo "==> Export Stalwart (snapshot cohérent)…"
# RocksDB n'aime pas la copie à chaud : on gèle le conteneur le temps de l'archive.
docker compose pause stalwart
docker run --rm -v mail-platform_stalwart-data:/data -v "$OUT":/backup alpine \
  tar czf /backup/stalwart-data.tar.gz -C /data .
docker run --rm -v mail-platform_stalwart-etc:/etc -v "$OUT":/backup alpine \
  tar czf /backup/stalwart-etc.tar.gz -C /etc .
docker compose unpause stalwart

echo "==> Copie de .env.example (référence, pas les secrets)…"
cp .env.example "$OUT/"

echo "==> Rétention : suppression des sauvegardes > ${RETENTION} j…"
find "$DEST" -mindepth 1 -maxdepth 1 -type d -mtime "+${RETENTION}" -exec rm -rf {} +

echo "==> Sauvegarde terminée : $OUT"
