#!/usr/bin/env python3
"""Fetch HN stories for scout monitoring."""
import urllib.request, json, sys

queries = [
    ("DeepSeek", "deepseek"),
    ("Claude/Anthropic", "claude+Anthropic"),
    ("AI agents", "AI+agent"),
    ("Hermes Agent", "hermes+agent"),
]

for label, q in queries:
    url = f"https://hn.algolia.com/api/v1/search?query={q}&tags=story&hitsPerPage=5"
    try:
        resp = urllib.request.urlopen(url, timeout=10)
        data = json.loads(resp.read())
        print(f"\n=== {label} ===")
        for h in data.get('hits', []):
            pts = h.get('points', 0)
            title = h.get('title', '')
            created = h.get('created_at', '')
            print(f"  [{pts}pts] {title} — {created}")
    except Exception as e:
        print(f"\n=== {label} === ERROR: {e}")
