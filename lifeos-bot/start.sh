#!/bin/bash
cd "$(dirname "$0")"
fuser -k 7777/tcp 2>/dev/null
.venv/bin/python main.py
