#!/bin/bash
# Общий конфиг БД для всех агентов Бизнес-Машины
# Доступ к PostgreSQL через SSH-туннель к хосту

export DB_HOST="91.132.57.16"
export DB_USER="root"
export DB_PASS="@ceTenn1s"
export DB_NAME="business_machine"
# Имя контейнера определяется динамически (Docker Swarm меняет суффикс при пересоздании)
export PG_CONTAINER_PATTERN="acetennis-hasura_acetennis-postgres"

# Функция для выполнения SQL-запроса
db_query() {
  local container
  container=$(sshpass -p "$DB_PASS" ssh -o StrictHostKeyChecking=no "$DB_USER@$DB_HOST" \
    "docker ps --filter name=$PG_CONTAINER_PATTERN --format '{{.Names}}' | head -1" 2>/dev/null)
  [ -z "$container" ] && { echo "ERROR: PostgreSQL container not found" >&2; return 1; }
  sshpass -p "$DB_PASS" ssh -o StrictHostKeyChecking=no "$DB_USER@$DB_HOST" \
    "docker exec $container psql -U postgres -d $DB_NAME -c \"$1\"" 2>/dev/null
}

# Функция для выполнения SQL из файла
db_query_file() {
  local container
  container=$(sshpass -p "$DB_PASS" ssh -o StrictHostKeyChecking=no "$DB_USER@$DB_HOST" \
    "docker ps --filter name=$PG_CONTAINER_PATTERN --format '{{.Names}}' | head -1" 2>/dev/null)
  [ -z "$container" ] && { echo "ERROR: PostgreSQL container not found" >&2; return 1; }
  sshpass -p "$DB_PASS" ssh -o StrictHostKeyChecking=no "$DB_USER@$DB_HOST" \
    "docker exec -i $container psql -U postgres -d $DB_NAME" < "$1" 2>/dev/null
}
