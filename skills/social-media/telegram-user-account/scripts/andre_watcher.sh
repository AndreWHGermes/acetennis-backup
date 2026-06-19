#!/bin/bash
# Watcher for @AndreStair — runs the python watcher and formats output for cron context

OUTPUT=$(/opt/data/venv_research/bin/python3 /opt/data/scripts/andre_watcher.py 2>&1)

# Validate JSON
echo "$OUTPUT" | python3 -c "import sys,json; json.load(sys.stdin); exit(0)" 2>/dev/null || {
    echo "WATCHER_ERROR: $OUTPUT"
    exit 1
}

# Format: NEW|dialog_name|sender_name|text
python3 -c "
import json, sys

data = json.load(sys.stdin)
if not data:
    exit(0)

for msg in data:
    sender = f\"{msg['sender_name']}\".strip()
    print(f\"NEW|{msg['dialog_name']}|{sender}|{msg['text'][:200]}\")
" <<< "$OUTPUT"
