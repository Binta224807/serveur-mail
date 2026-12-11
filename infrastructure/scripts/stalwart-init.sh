#!/usr/bin/env bash
# =============================================================================
# stalwart-init.sh — Bootstrap automatisé de Stalwart (environnement local)
#
# Prérequis : docker compose up -d stalwart
# Effet     : soumet l'objet Bootstrap via l'API JMAP (x:Bootstrap/set),
#             redémarre le conteneur, puis vérifie que JMAP répond sur 443.
#
# Usage     : ./infrastructure/scripts/stalwart-init.sh
# Variables : STALWART_ADMIN_USER / STALWART_ADMIN_PASSWORD / MAIL_TEST_DOMAIN
#             (chargées depuis .env si présent)
# =============================================================================
set -euo pipefail

cd "$(dirname "$0")/../.."

if [ -f .env ]; then
  set -a; . ./.env; set +a
fi

ADMIN_USER="${STALWART_ADMIN_USER:-admin}"
ADMIN_PASS="${STALWART_ADMIN_PASSWORD:?STALWART_ADMIN_PASSWORD manquant dans .env}"
TEST_DOMAIN="${MAIL_TEST_DOMAIN:-example.test}"
BOOTSTRAP_URL="http://127.0.0.1:8180/jmap/"

echo "==> Attente du mode bootstrap de Stalwart sur ${BOOTSTRAP_URL}…"
for i in $(seq 1 60); do
  if curl -fs -o /dev/null "http://127.0.0.1:8180/"; then break; fi
  sleep 2
done

echo "==> Soumission de l'objet Bootstrap (hostname=mail.${TEST_DOMAIN}, domain=${TEST_DOMAIN})…"
RESPONSE=$(curl -fsS -u "${ADMIN_USER}:${ADMIN_PASS}" \
  -X POST "${BOOTSTRAP_URL}" \
  -H 'Content-Type: application/json' \
  -d "{
    \"methodCalls\": [
      [\"x:Bootstrap/set\", {
        \"update\": {
          \"singleton\": {
            \"defaultHostname\": \"mail.${TEST_DOMAIN}\",
            \"defaultDomain\": \"${TEST_DOMAIN}\",
            \"requestTlsCertificate\": false,
            \"generateDkimKeys\": true,
            \"dataStore\": {\"@type\": \"RocksDb\", \"path\": \"/var/lib/stalwart/\"},
            \"blobStore\": {\"@type\": \"Default\"},
            \"searchStore\": {\"@type\": \"Default\"},
            \"inMemoryStore\": {\"@type\": \"Default\"},
            \"directory\": {\"@type\": \"Internal\"},
            \"tracer\": {\"@type\": \"Log\", \"path\": \"/var/log/stalwart/\"},
            \"dnsServer\": {\"@type\": \"Manual\"},
            \"publishMx\": false
          }
        }
      }, \"c1\"]
    ],
    \"using\": [\"urn:ietf:params:jmap:core\", \"urn:stalwart:jmap\"]
  }")

echo "${RESPONSE}"

if echo "${RESPONSE}" | grep -q '"methodErrors"\|"error"'; then
  echo "!! Le bootstrap a échoué — si le serveur était déjà initialisé, c'est normal."
  exit 0
fi

echo "==> Redémarrage de Stalwart pour sortir du mode bootstrap…"
docker compose restart stalwart

echo "==> Attente du listener JMAP (https://127.0.0.1:8443)…"
for i in $(seq 1 60); do
  if curl -fsk -o /dev/null "https://127.0.0.1:8443/.well-known/jmap"; then
    echo "==> Stalwart opérationnel : JMAP actif, certificat auto-signé local."
    exit 0
  fi
  sleep 2
done

echo "!! Stalwart n'a pas répondu à temps — vérifier 'docker compose logs stalwart'." >&2
exit 1
