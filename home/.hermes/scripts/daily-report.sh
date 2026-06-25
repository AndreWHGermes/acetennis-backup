#!/bin/bash
# daily-report.sh — собирает базовые метрики для ежедневного отчёта
set -euo pipefail

echo "=== Daily Report ==="
echo "Date: $(date -Iseconds)"
echo ""
echo "--- Стоимость по задачам ---"
echo "No cost data available yet"
echo ""
echo "---HEALTH---"
echo "{\"vault\": true, \"ram_available_mb\": $(free -m | awk '/^Mem:/ {print $7}'), \"disk_usage_pct\": $(df / | awk 'NR==2 {gsub(/%/,""); print $5}'), \"load_1m\": $(cat /proc/loadavg | awk '{print $1}')}"
echo ""
echo "---JSON_FOR_DASHBOARD---"
echo "{\"daily_report\": {\"date\": \"$(date -I)\", \"status\": \"ok\"}}"
