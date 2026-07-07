#!/bin/bash
cd /opt/data/lifeos
source .venv/bin/activate
fuser -k 7777/tcp 2>/dev/null
python -m uvicorn main:app --host 0.0.0.0 --port 7777
