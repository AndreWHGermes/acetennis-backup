#!/bin/bash
# Copy and run the P&L mart SQL
cd /opt/bormostats
scp /opt/bormostats/workers/app/sql/marts/mrt_pnl_monthly.sql root@172.17.0.1:/opt/bormostats/workers/app/sql/marts/mrt_pnl_monthly.sql 2>&1
sleep 2
# Run the mart SQL
cat /opt/bormostats/workers/app/sql/marts/mrt_pnl_monthly.sql | while IFS= read -r line; do echo "$line"; done | ssh root@172.17.0.1 "docker exec -i bormostats-clickhouse-1 clickhouse-client --database=mp_analytics" 2>&1
