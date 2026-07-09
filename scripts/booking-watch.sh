#!/bin/bash
# Watcher for booking server (port 8110)
# Restarts if the server is not responding

if ! curl -sf http://localhost:8110/api/health > /dev/null 2>&1; then
    cd /opt/data/builder || exit 1
    pkill -f "server.py" 2>/dev/null
    sleep 1
    /opt/data/builder/.venv/bin/python3 server.py > /opt/data/logs/booking-server.log 2>&1 &
    echo "Booking server restarted at $(date)" >> /opt/data/logs/booking-watch.log
fi
