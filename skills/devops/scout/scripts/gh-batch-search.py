#!/usr/bin/env python3
"""
Standalone GitHub batch search for Scout Daily Cron (Mode A).

Run this as a standalone file when execute_code() shell quoting is fragile.
Usage:  python3 /path/to/gh-batch-search.py

Handles:
  - 5 GitHub API searches (Hermes, AI Agents, DeepSeek/MCP, Hermes UI, New 7d)
  - JSON parsing via urllib.request (no shell quoting issues)
  - Rate-limit handling (1s sleep between calls)
  - Structured output for report building

Why standalone .py instead of execute_code():
  - execute_code() passes commands through terminal() which can mangle
    shell quoting on complex f-strings with quotes inside quotes
  - urllib.request.urlopen() avoids curl entirely — no shell at all
  - Works without GH_TOKEN (60 req/h limit handles the 5 searches easily)
"""
import urllib.request, json, time, sys, os
from datetime import datetime, timedelta

PAST_7D = (datetime.now() - timedelta(days=7)).strftime('%Y-%m-%d')
MIN_STARS = 50

QUERIES = [
    ('Hermes Ecosystem', f'https://api.github.com/search/repositories?q=hermes+agent+AI&sort=stars&order=desc&per_page=10'),
    ('AI Agent Frameworks', 'https://api.github.com/search/repositories?q=AI+agent+tool+OR+agent+framework+python+automation&sort=stars&order=desc&per_page=10'),
    ('DeepSeek/MCP', 'https://api.github.com/search/repositories?q=deepseek+agent+OR+deepseek+tool+OR+mcp+server&sort=stars&order=desc&per_page=10'),
    ('Hermes UI/Dashboard', 'https://api.github.com/search/repositories?q=hermes+dashboard+OR+hermes+web+OR+hermes+desktop&sort=stars&order=desc&per_page=10'),
    ('New last 7 days', f'https://api.github.com/search/repositories?q=AI+agent+OR+LLM+tool+OR+mcp+server+created:%3E{PAST_7D}&sort=stars&order=desc&per_page=10'),
]

def fetch_json(url):
    """Fetch and parse JSON from a URL with proper User-Agent header."""
    req = urllib.request.Request(url, headers={'User-Agent': 'ScoutBot/1.0'})
    resp = urllib.request.urlopen(req, timeout=15)
    return json.loads(resp.read().decode())

all_findings = []

for label, url in QUERIES:
    try:
        data = fetch_json(url)
        total = data.get('total_count', 0)
        items = data.get('items', [])
        print(f'{label}: {total} total, {len(items)} items returned')
        for repo in items:
            stars = repo.get('stargazers_count', 0)
            if stars >= MIN_STARS:
                all_findings.append({
                    'source': label,
                    'name': repo['full_name'],
                    'stars': stars,
                    'url': repo['html_url'],
                    'desc': (repo.get('description') or '')[:120],
                    'lang': repo.get('language') or 'N/A',
                    'created': (repo.get('created_at') or '')[:10],
                })
    except Exception as e:
        print(f'{label}: ERROR - {e}')
    time.sleep(1)

F = sorted(all_findings, key=lambda x: x['stars'], reverse=True)
print(f'\n--- Repos >= {MIN_STARS} stars ({len(F)} total) ---')
for repo in F:
    print(f"  {repo['stars']:>6}star {repo['name']:45s} [{repo['lang']:10s}] created:{repo['created']} {repo['desc'][:80]}")
