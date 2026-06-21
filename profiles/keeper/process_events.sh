#!/bin/bash
set -euo pipefail
source /opt/data/profiles/shared/db_config.sh

echo "=== STEP 1: Schema ==="
container=$(sshpass -p "$DB_PASS" ssh -o StrictHostKeyChecking=no -o ConnectTimeout=10 \
  "$DB_USER@$DB_HOST" \
  "docker ps --filter name=$PG_CONTAINER_PATTERN --format '{{.Names}}' | head -1")
echo "Container: $container"

sshpass -p "$DB_PASS" ssh -o StrictHostKeyChecking=no -o ConnectTimeout=10 \
  "$DB_USER@$DB_HOST" \
  "docker exec $container psql -U postgres -d $DB_NAME -c '\d agent_events'"

echo ""
echo "=== STEP 2: Unprocessed Events ==="
sshpass -p "$DB_PASS" ssh -o StrictHostKeyChecking=no -o ConnectTimeout=10 \
  "$DB_USER@$DB_HOST" \
  "docker exec $container psql -U postgres -d $DB_NAME -c \"SELECT id, agent_id, project_id, event_type, payload, created_at, processed FROM agent_events WHERE processed = false ORDER BY created_at ASC;\""
