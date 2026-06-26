#!/bin/bash
cd /opt/data/marketplace
uv pip install --python /opt/data/marketplace/.venv/bin/python fastapi uvicorn httpx aiofiles 2>&1
echo "EXIT_CODE=$?"
