#!/usr/bin/env python3
import urllib.request, json

with open('/opt/data/ls_token.txt') as f:
    token = f.read().strip()

# Try sirena-ai.ru API paths
endpoints = [
    "https://sirena-ai.ru/api/v1/user",
    "https://sirena-ai.ru/api/v1/profile",
    "https://sirena-ai.ru/api/v1/me",
    "https://sirena-ai.ru/api/user",
    "https://sirena-ai.ru/api/profile",
    "https://sirena-ai.ru/api/me",
    "https://sirena-ai.ru/api/wb/product",
    "https://sirena-ai.ru/api/wb/search",
    "https://sirena-ai.ru/api/auth/verify",
    "https://sirena-ai.ru/v1/profile",
]

for url in endpoints:
    req = urllib.request.Request(url)
    auth_val = "Bearer " + token
    req.add_header("Authorization", auth_val)
    req.add_header("Content-Type", "application/json")
    try:
        with urllib.request.urlopen(req, timeout=10) as resp:
            body = resp.read().decode()[:300]
            print("OK", url, "->", resp.status, body)
    except urllib.error.HTTPError as e:
        try:
            body = e.read().decode()[:200]
        except:
            body = str(e)
        print("ERR", url, "->", e.code, body)
    except Exception as e:
        print("FAIL", url, "->", e)
