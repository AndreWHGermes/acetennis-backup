#!/bin/bash
# Get CH password from env
PASSWORD=$(grep CH_PASSWORD /opt/bormostats/.env | head -1 | cut -d= -f2)
docker exec bormostats-clickhouse-1 clickhouse-client -u analytics_app --password "$PASSWORD" -d mp_analytics -q "
SELECT 
    marketplace, 
    account_id, 
    count() as sales_count,
    round(sum(price_gross), 0) as total_revenue
FROM stg_sales 
WHERE day >= '2026-06-01'
GROUP BY marketplace, account_id 
ORDER BY marketplace, account_id
"
