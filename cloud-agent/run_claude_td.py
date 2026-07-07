#!/usr/bin/env python3
"""Загрузчик: запускает Claude Code с переменными для TokenDance"""
import os, sys, subprocess

td_key_path = "/opt/data/.td_key"
claude_path = "/opt/data/cloud-agent/node_modules/@anthropic-ai/claude-code-linux-x64/claude"

# Читаем ключ
with open(td_key_path) as f:
    td_key = f.read().strip()

# Устанавливаем переменные окружения
env = os.environ.copy()
env["ANTHROPIC_BASE_URL"] = "http://127.0.0.1:8765"
env["ANTHROPIC_API_KEY"] = td_key
env["ANTHROPIC_MODEL"] = "claude-sonnet-4-6"
env["CLAUDE_CODE_SUBAGENT_MODEL"] = "claude-sonnet-4-6"
env["CLAUDE_CODE_EFFORT_LEVEL"] = "max"

# Запускаем
os.execve(claude_path, [claude_path] + sys.argv[1:], env)
