#!/bin/bash
# Watchdog: check fitclub server on port 8110, restart if down
if ! curl -sf http://localhost:8110/api/v1/health > /dev/null 2>&1; then
  cd /opt/data/builder && /opt/hermes/.venv/bin/python3 server.py &
  echo "$(date): Server restarted" >> /opt/data/builder/server-watchdog.log
fi
