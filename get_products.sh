#!/bin/bash
# Get product info from BormoStats
HOST="91.132.57.16"
KEY="~/.ssh/id_ed25519"

P=$(ssh -i $KEY -o StrictHostKeyChecking=no -o ConnectTimeout=10 root@$HOST "grep CH_PASSWORD /opt/bormostats/.env | head -1 | cut -d= -f2")
echo "Password length: ${#P}"

ssh -i $KEY -o StrictHostKeyChecking=no -o ConnectTimeout=10 root@$HOST "docker exec bormostats-clickhouse-1 clickhouse-client -u analytics_app --password \"$P\" -d mp_analytics -q \"SELECT nm_id, argMax(JSONExtractString(payload, 'supplierArticle'), event_ts) as article, argMax(JSONExtractString(payload, 'supplierName'), event_ts) as sname, argMax(JSONExtractString(payload, 'brand'), event_ts) as brand, argMax(JSONExtractString(payload, 'subject'), event_ts) as subject FROM raw_wb_sales WHERE nm_id > 0 AND event_ts >= now() - 30 GROUP BY nm_id ORDER BY nm_id FORMAT PrettyCompact\""
