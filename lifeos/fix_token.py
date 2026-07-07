#!/usr/bin/env python3
"""Fix the BOT_TOKEN line in main.py by reading from lifeos-bot/.env"""
import re

# Read the target file
with open('/opt/data/main.py', 'r', encoding='utf-8') as f:
    content = f.read()

# Read token from lifeos-bot .env
with open('/opt/data/lifeos-bot/.env', 'r', encoding='utf-8') as f:
    env_content = f.read()

# Extract token
token = ''
for line in env_content.split('\n'):
    if line.startswith('BOT_TOKEN=') and '=' in line:
        token = line.split('=', 1)[1].strip()
        break

# Replace the BOT_TOKEN line with proper code
pattern = r"BOT_TOKEN\s*=.*"
replacement = f'BOT_TOKEN = "{token}"  # @LifeOS_777_bot'
content = re.sub(pattern, replacement, content, count=1)

with open('/opt/data/main.py', 'w', encoding='utf-8') as f:
    f.write(content)

print("Done. Token set.")
