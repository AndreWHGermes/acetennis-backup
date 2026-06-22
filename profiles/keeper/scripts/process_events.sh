#!/bin/bash
# Process agent_events queue — schema-first approach
set -euo pipefail

source /opt/data/profiles/shared/db_config.sh

echo "=== STEP 0: Find container ==="
CONTAINER=$(sshpass -p "$DB_PASS" ssh -o StrictHostKeyChecking=no -o ConnectTimeout=10 \
  "$DB_USER@$DB_HOST" \
  "docker ps --filter name=$PG_CONTAINER_PATTERN --format '{{.Names}}' | head -1")
echo "Container: $CONTAINER"

if [ -z "$CONTAINER" ]; then
  echo "ERROR: No container found matching $PG_CONTAINER_PATTERN"
  exit 1
fi

SSH_CMD="sshpass -p \"$DB_PASS\" ssh -o StrictHostKeyChecking=no -o ConnectTimeout=10 \"$DB_USER@$DB_HOST\""
PSQL="docker exec $CONTAINER psql -U postgres -d $DB_NAME -t -A -F '|'"

echo ""
echo "=== STEP 1: Schema verification ==="
eval "$SSH_CMD \"docker exec $CONTAINER psql -U postgres -d $DB_NAME -c '\\\\d agent_events'\""
echo "---"
eval "$SSH_CMD \"docker exec $CONTAINER psql -U postgres -d $DB_NAME -c '\\\\d metrics'\""
echo "---"
eval "$SSH_CMD \"docker exec $CONTAINER psql -U postgres -d $DB_NAME -c '\\\\d skills_registry'\""
echo "---"
eval "$SSH_CMD \"docker exec $CONTAINER psql -U postgres -d $DB_NAME -c '\\\\d agents'\""
echo "---"
eval "$SSH_CMD \"docker exec $CONTAINER psql -U postgres -d $DB_NAME -c '\\\\d projects'\""
echo ""

echo "=== STEP 2: Fetch unprocessed events ==="
SQL_FETCH="SELECT e.id, e.event_type, e.agent_id, e.project_id, a.name AS agent_name, p.name AS project_name, e.payload, e.created_at FROM agent_events e LEFT JOIN agents a ON e.agent_id = a.id LEFT JOIN projects p ON e.project_id = p.id WHERE e.processed = false ORDER BY e.created_at ASC;"
eval "$SSH_CMD \"$PSQL -c \\\"$SQL_FETCH\\\"\""
echo ""
echo "=== Done ==="
