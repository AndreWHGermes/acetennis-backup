#!/bin/bash
# Get detailed info about the tennis postgres tables
ssh -o StrictHostKeyChecking=no -o ConnectTimeout=15 \
    -i /opt/data/home/.ssh/id_ed25519 root@172.17.0.1 \
    'CONTAINER=$(docker ps --format "{{.Names}}" | grep postgres | head -1)
docker exec $CONTAINER psql -U postgres -d postgres -c "
SELECT 
    relname as table_name, 
    pg_size_pretty(pg_total_relation_size(relid)) as total_size,
    n_live_tup as rows
FROM pg_stat_user_tables 
ORDER BY pg_total_relation_size(relid) DESC;
"
'
