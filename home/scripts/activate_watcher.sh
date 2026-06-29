#!/bin/sh
cd /opt/data
export PYTHONPATH="/opt/data/tools:/opt/data:$PYTHONPATH"
/opt/hermes/.venv/bin/python3 -c "
import sys
sys.path.insert(0, '/opt/data/tools')
sys.path.insert(0, '/opt/data')
import delegation_watcher
w = delegation_watcher.get_watcher()
print(f'[watcher] Activated: {w}')
"
