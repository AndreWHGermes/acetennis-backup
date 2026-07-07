#!/bin/bash
# Headroom proxy for Бизнес-Машина / Hermes Agent
# Агрессивное сжатие контекста: 60-95% экономии токенов
set -o allexport
source /opt/data/.env 2>/dev/null || true
set +o allexport

# Headroom API key for DeepSeek upstream
export HEADROOM_API_KEY="${DEEPSEEK_API_KEY}"
export OPENAI_TARGET_API_URL="https://api.deepseek.com/v1"

# Output optimization — сокращает выходные токены
export HEADROOM_OUTPUT_SHAPER=1
export HEADROOM_VERBOSITY_AUTOTUNE=1

# Activate venv
. /opt/data/lifeos-bot/.venv/bin/activate

exec headroom proxy \
  --port 8787 \
  --host 127.0.0.1 \
  --log-file /opt/data/headroom-proxy.log \
  2>&1
