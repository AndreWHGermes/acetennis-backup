#!/bin/bash
# Gemini Vision Proxy — запуск с env из .env
export HOME=/opt/data
cd /opt/data

# Source the env file to get GOOGLE_API_KEY into environment
set -a
source <(grep -E '^GOOGLE_API_KEY=' /opt/data/.env)
set +a

# Kill existing if any
[ -f /tmp/vision-proxy.pid ] && kill $(cat /tmp/vision-proxy.pid) 2>/dev/null
sleep 1

# Start proxy
nohup python3 /opt/data/tools/gemini-vision-proxy.py \
  > /tmp/vision-proxy.log 2>&1 &
echo $! > /tmp/vision-proxy.pid

echo "Vision proxy started, PID $(cat /tmp/vision-proxy.pid)"
