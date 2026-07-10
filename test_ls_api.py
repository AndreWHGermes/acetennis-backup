#!/usr/bin/env python3
import subprocess, json

with open('/opt/data/ls_token.txt') as f:
    token = f.read().strip()

base = "https://sirena-ai.ru"
paths = ["wb/product", "wb/search"]

for path in paths:
    cmd = ["curl", "-s", "-v", "-H", f"Authorization: Bearer {token}", f"{base}/{path}"]
    result = subprocess.run(cmd, capture_output=True, text=True, timeout=15)
    # Get Location headers
    for line in result.stderr.split('\n'):
        if 'location' in line.lower() or 'HTTP/' in line:
            print(f"{path}: {line}")
    print("---")
