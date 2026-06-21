# Keeper Cron Pitfalls

## db_query() shell function — quoting failures

The `db_query()` helper defined in `db_config.sh` wraps SQL in `-c \"...\"` inside a double-quoted SSH command. This causes quoting collisions when SQL itself contains double quotes (e.g. `WHERE x = "y"` or `-c "SELECT ..."`). The function silently returns empty output with exit code 1.

### Symptom
```bash
source db_config.sh && db_query "SELECT ..."  # empty output, exit 1
```

### Fix: manual sshpass pattern
Break into explicit steps:
```bash
source /opt/data/profiles/shared/db_config.sh
CONTAINER=$(sshpass -p "$DB_PASS" ssh -o StrictHostKeyChecking=no "$DB_USER@$DB_HOST" \
  "docker ps --filter name=$PG_CONTAINER_PATTERN --format '{{.Names}}' | head -1")
sshpass -p "$DB_PASS" ssh -o StrictHostKeyChecking=no "$DB_USER@$DB_HOST" \
  "docker exec $CONTAINER psql -U postgres -d $DB_NAME -c \"<SQL>\""
```

For multi-line or complex SQL, pipe via stdin:
```bash
echo "<SQL>" | sshpass -p "$DB_PASS" ssh -o StrictHostKeyChecking=no "$DB_USER@$DB_HOST" \
  "docker exec -i $CONTAINER psql -U postgres -d $DB_NAME"
```

## Container name is dynamic (Docker Swarm)

The `db_config.sh` uses `PG_CONTAINER_PATTERN` with `head -1` because Swarm appends a random suffix on each redeploy. Always resolve the container name fresh — never hardcode it.

## agent_events schema vs SOUL.md spec

The Keeper's SOUL.md references `source_agent` and `target_agent` columns that **do not exist**. Real schema:
```
id | agent_id | project_id | event_type | payload | created_at | processed
```
Always run `\d agent_events` before querying.
