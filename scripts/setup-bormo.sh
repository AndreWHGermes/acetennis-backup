#!/bin/bash
# Setup script for BormoStats - run on host
set -e

cd /opt/bormostats

# Create .env file
cat > .env << 'ENVEOF'
STACK_NAME=bormostats
APP_ENV=dev
LOG_LEVEL=INFO
TZ=Europe/Moscow
CLICKHOUSE_MEMORY_LIMIT=1g
CLICKHOUSE_MEMORY_RESERVATION=256m
CH_DB=mp_analytics
BACKEND_HOST_PORT=18080
BACKEND_TLS_HOST_PORT=18443
TLS_SERVER_NAME=localhost
TLS_CERT_DAYS=30
METABASE_MEMORY_LIMIT=
METABASE_MEMORY_RESERVATION=
WB_STATISTICS_API_KEY=
OZON_CLIENT_ID=
OZON_API_KEY=
ENVEOF

echo "Env created"

# Start docker compose
docker compose -f infra/docker/docker-compose.yml up -d --build 2>&1
echo "DONE"
