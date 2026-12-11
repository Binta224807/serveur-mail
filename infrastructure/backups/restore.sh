#!/usr/bin/env bash
# =============================================================================
# restore.sh — Restauration depuis une sauvegarde créée par backup.sh
#
# Usage   : ./infrastructure/backups/restore.sh <répertoire-de-sauvegarde>
#           ex. ./infrastructure/backups/restore.sh /backups/20261211-030000
#
# ⚠️  ÉCRASE les données actuelles de PostgreSQL et de Stalwart.
# =============================================================================
set -euo pipefail

SRC="${1:?Indiquer le répertoire de sauvegarde (contenant postgres.sql.gz).}"
cd "$(dirname "$0")/../.."
[ -f .env ] && { set -a; . ./.env; set +a; }

[ -f "$SRC/postgres.sql.gz" ] || { echo "postgres.sql.gz introuvable dans $SRC" >&2; exit 1; }

echo "==> Arrêt des services dépendants…"
docker compose stop backend celery-worker celery-beat stalwart

echo "==> Restauration PostgreSQL…"
docker compose start postgres
sleep 3
gunzip -c "$SRC/postgres.sql.gz" | docker compose exec -T postgres \
  psql -U "${POSTGRES_USER}" -d "${POSTGRES_DB}" -v ON_ERROR_STOP=1 -f -

echo "==> Restauration des volumes Stalwart…"
docker run --rm -v mail-platform_stalwart-data:/data -v "$SRC":/backup alpine \
  sh -c 'rm -rf /data/* && tar xzf /backup/stalwart-data.tar.gz -C /data'
docker run --rm -v mail-platform_stalwart-etc:/etc -v "$SRC":/backup alpine \
  sh -c 'rm -rf /etc/* && tar xzf /backup/stalwart-etc.tar.gz -C /etc'

echo "==> Redémarrage complet…"
docker compose up -d

echo "==> Restauration terminée. Vérifier : docker compose ps + envoi d'un mail test."
