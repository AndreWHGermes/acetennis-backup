#!/bin/bash
# Fix: update the Claude Code wrapper timeout from 300s to 600s
sed -i 's/timeout=300/timeout=600/g' /opt/data/vault/run_claude.py
echo "Fixed: timeout 300 -> 600 in run_claude.py"
