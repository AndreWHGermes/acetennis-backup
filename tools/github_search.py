#!/usr/bin/env python3
"""Поиск Telegram инструментов на GitHub."""
import json, urllib.request, sys

QUERIES = [
    "telegram mtproto userbot",
    "telegram multi account manager",
    "telegram mass messaging tool",
    "telegram channel parser scraper",
    "telegram pyrogram tools",
    "telegram account automation",
    "telegram bot manager mtproto"
]

for q in QUERIES:
    url = f"https://api.github.com/search/repositories?q={urllib.parse.quote(q)}&sort=stars&order=desc&per_page=5"
    try:
        req = urllib.request.Request(url)
        with urllib.request.urlopen(req, timeout=10) as resp:
            data = json.loads(resp.read())
            items = data.get('items', [])
            if items:
                print(f"\n{'='*60}")
                print(f"🔍 {q}")
                print('='*60)
                for r in items[:5]:
                    lang = r.get('language') or '—'
                    desc = (r.get('description') or '—')[:120]
                    print(f"⭐ {r['stargazers_count']:>5} | {r['name']:35s} | {lang:10s}")
                    print(f"   {desc}")
                    print(f"   {r['html_url']}")
                    print()
    except Exception as e:
        print(f"⚠️ {q}: {e}")
