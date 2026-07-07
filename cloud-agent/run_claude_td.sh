#!/bin/bash
CLAUDE_PATH="/opt/data/cloud-agent/node_modules/@anthropic-ai/claude-code-linux-x64/claude"
export ANTHROPIC_BASE_URL="http://127.0.0.1:8765"
export ANTHROPIC_API_KEY=$(cat /opt/data/.td_key)
export ANTHROPIC_MODEL="claude-sonnet-4-6"
export CLAUDE_CODE_SUBAGENT_MODEL="claude-sonnet-4-6"
export CLAUDE_CODE_EFFORT_LEVEL="max"
exec "$CLAUDE_PATH" "$@"
