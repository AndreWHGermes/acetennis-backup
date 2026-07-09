#!/usr/bin/env python3
"""Scout: GitHub search for new AI agent tools."""
import urllib.request, json, time, sys
from datetime import datetime, timedelta

today = datetime.now().strftime('%Y-%m-%d')
past_7d = (datetime.now() - timedelta(days=7)).strftime('%Y-%m-%d')

queries = [
    ('Hermes Ecosystem', f'https://api.github.com/search/repositories?q=hermes+agent+AI&sort=stars&order=desc&per_page=10'),
    ('AI Agent Frameworks', 'https://api.github.com/search/repositories?q=AI+agent+tool+OR+agent+framework+python+automation&sort=stars&order=desc&per_page=10'),
    ('DeepSeek/MCP', 'https://api.github.com/search/repositories?q=deepseek+agent+OR+deepseek+tool+OR+mcp+server&sort=stars&order=desc&per_page=10'),
    ('Hermes UI/Dashboard', 'https://api.github.com/search/repositories?q=hermes+dashboard+OR+hermes+web+OR+hermes+desktop&sort=stars&order=desc&per_page=10'),
    ('New last 7 days', f'https://api.github.com/search/repositories?q=AI+agent+OR+LLM+tool+OR+mcp+server+created:%3E{past_7d}&sort=stars&order=desc&per_page=10'),
]

all_findings = []

for label, url in queries:
    try:
        req = urllib.request.Request(url, headers={'User-Agent': 'ScoutBot/1.0'})
        resp = urllib.request.urlopen(req, timeout=15)
        data = json.loads(resp.read().decode())
        total = data.get('total_count', 0)
        items = data.get('items', [])
        print(f'{label}: {total} total, {len(items)} items returned')
        for repo in items:
            stars = repo.get('stargazers_count', 0)
            if stars >= 50:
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

print(f'\n--- Repos >=50 stars ({len(all_findings)} total) ---')
F = sorted(all_findings, key=lambda x: x['stars'], reverse=True)
for repo in F:
    print(f"  {repo['stars']:>6}star {repo['name']:45s} [{repo['lang']:10s}] created:{repo['created']} {repo['desc'][:80]}")

# Save raw findings
with open('/opt/data/tmp/scout_findings.json', 'w') as f:
    json.dump({'findings': F, 'today': today, 'timestamp': datetime.now().isoformat()}, f, ensure_ascii=False)
print(f'\nSaved {len(F)} findings to /opt/data/tmp/scout_findings.json')
