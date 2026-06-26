#!/bin/bash
# Startup script for Marketplace Dashboard
cd /opt/data/marketplace
source .venv/bin/activate 2>/dev/null || source /opt/data/marketplace/.venv/bin/activate
exec /opt/data/marketplace/.venv/bin/python3 /opt/data/marketplace/backend/main.py
