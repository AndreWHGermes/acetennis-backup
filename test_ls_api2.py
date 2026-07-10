#!/usr/bin/env python3
import urllib.request, json, sys

with open('/opt/data/ls_token.txt') as f:
    token = f.read().strip()

endpoints = [
    "https://api.likestats.io/v1/wb",
    "https://api.likestats.io/v1/wb/search",
    "https://api.likestats.io/v1/product",
    "https://api.likestats.io/v1/seller",
    "https://api.likestats.io/v1/category",
    "https://api.likestats.io/v1/niche",
]

for url in endpoints:
    req = urllib.request.Request(url)
    auth_val = "Bearer " + token
    req.add_header("Authorization", auth_val)
    try:
        with urllib.request.urlopen(req, timeout=10) as resp:
            body = resp.read().decode()[:300]
            print("OK", url, "->", resp.status, body)
    except urllib.error.HTTPError as e:
        body = e.read().decode()[:200] if e.fp else ""
        print("ERR", url, "->", e.code, body)
    except Exception as e:
        print("FAIL", url, "->", e)
