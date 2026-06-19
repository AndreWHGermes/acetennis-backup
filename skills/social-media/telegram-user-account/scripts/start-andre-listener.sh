#!/bin/bash
# Start @AndreStair listener + reactor pipeline (real-time message watcher)
# Usage: bash /opt/data/scripts/start-andre-listener.sh

PID_FILE="/tmp/andre_stair_listener.pid"

if [ -f "$PID_FILE" ]; then
    OLD_PID=$(cat "$PID_FILE")
    if kill -0 "$OLD_PID" 2>/dev/null; then
        echo "Listener already running (PID: $OLD_PID)"
        echo "Health: http://127.0.0.1:8770"
        exit 0
    fi
    rm -f "$PID_FILE"
fi

nohup bash -c '
cd /opt/data
exec /opt/data/venv_research/bin/python3 /opt/data/scripts/andre_listener.py 2>&1 \
| exec /opt/data/venv_research/bin/python3 /opt/data/scripts/andre_reactor.py 2>&1
' > /tmp/andre_stair_listener.log 2>&1 &

PID=$!
echo $PID > "$PID_FILE"
echo "✅ @AndreStair listener started (PID: $PID)"
echo "Log: /tmp/andre_stair_listener.log"
echo "Health: http://127.0.0.1:8770"
