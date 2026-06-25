#!/bin/bash
# Get app and frontend file listings
ssh -o StrictHostKeyChecking=no -o ConnectTimeout=15 \
    -i /opt/data/home/.ssh/id_ed25519 root@172.17.0.1 \
    'APP=$(docker ps --format "{{.Names}}" | grep app-app | head -1)
docker exec $APP sh -c "ls -la /app/" 2>/dev/null
echo "---"
docker exec $APP sh -c "find /app -type f | head -20" 2>/dev/null
echo "=== FRONTEND ==="
FRONT=$(docker ps --format "{{.Names}}" | grep frontend | head -1)
docker exec $FRONT sh -c "find / -type d -name html | head -5" 2>/dev/null
docker exec $FRONT sh -c "find / -type f -name \"*.html\" 2>/dev/null | head -10" 2>/dev/null
echo "=== APP SIZE ==="
docker exec $APP sh -c "du -sh /app/ 2>/dev/null" 2>/dev/null
echo "=== UPLOADS ==="
du -sh /root/acetennis-backend/ 2>/dev/null
find /root/acetennis-backend/uploads -type f | head -20 2>/dev/null
'
