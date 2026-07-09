#!/usr/bin/env python3
"""
Batch GitHub search for Scout Daily Cron (Mode A).

Copy the ENTIRE content below into an execute_code() call.

Handles:
  - GH_TOKEN extraction from ~/.hermes/config.yaml (multiple YAML formats)
  - 5 GitHub API searches with sleep between calls to avoid rate limiting
  - Rate-limit detection and reporting
  - JSON parsing with error resilience
  - Structured output for report building

Key design decisions:
  - GH_TOKEN is exported as a SHELL variable via terminal(), then referenced
    via $GH_TOKEN inside curl commands. This avoids f-string quoting issues
    where special characters in the token (+ / =) break shell parsing.
  - DO NOT assemble auth headers in Python f-strings. Always use shell env vars.
  - 1.2s sleep between calls: 5 queries x 2 (search + detail) = 10 req/min
"""

from hermes_tools import terminal
from datetime import datetime, timedelta
import json, time

PAST_7D = (datetime.now() - timedelta(days=7)).strftime('%Y-%m-%d')
MIN_STARS = 50
SLEEP_SEC = 1.2

# ── 1. Extract GH_TOKEN from config.yaml ──────────────────────────
r = terminal("""
  TOKEN=$(grep -i "github_token" ~/.hermes/config.yaml 2>/dev/null \
    | sed 's/.*github_token[[:space:]]*[:=][[:space:]]*//' \
    | sed 's/^"//;s/"$//' \
    | tr -d '\\n')
  if [ -n "$TOKEN" ]; then
    export GH_TOKEN=***    echo "TOKEN_FOUND:${#TOKEN} chars"
  else
    echo "TOKEN_MISSING"
  fi
""")
token_line = r['output'].strip()
HAS_TOKEN = token_line.startswith('TOKEN_FOUND')

# ── 2. Define the 5 searches ───────────────────────────────────────
SEARCHES = [
    ('Hermes Ecosystem',
     'hermes+agent+AI'),
    ('AI Agent Frameworks',
     'AI+agent+tool+OR+agent+framework+python+automation'),
    ('DeepSeek/MCP Ecosystem',
     'deepseek+agent+OR+deepseek+tool+OR+mcp+server'),
    ('Hermes UI/Dashboard',
     'hermes+dashboard+OR+hermes+web+OR+hermes+desktop'),
    ('New last 7 days',
     f'AI+agent+OR+LLM+tool+OR+mcp+server+created:%3E{PAST_7D}'),
]

# ── 3. Safe GitHub search ─────────────────────────────────────────
# Auth header uses $GH_TOKEN as a shell variable (set above via export).
# This is SAFE because curl resolves the env var at runtime, NOT via
# Python f-string interpolation of the token value.
def gh_search(query, has_token, min_stars=50):
    BASE = 'https://api.github.com/search/repositories?q='
    if has_token:
        cmd = f'curl -s -H "Authorization: token *** "$GH_TOKEN" "{BASE}{query}&sort=stars&order=desc&per_page=10"'
    else:
        cmd = f'curl -s "https://api.github.com/search/repositories?q={query}&sort=stars&order=desc&per_page=10"'

    body = terminal(cmd)['output']

    # Rate limit or error detection
    if 'API rate limit exceeded' in body:
        return [], 0, 'RATE_LIMITED'
    if '"message"' in body[:300] and '"documentation_url"' in body[:300]:
        try:
            msg = json.loads(body).get('message', '')
            if 'rate limit' in msg.lower():
                return [], 0, 'RATE_LIMITED'
            return [], 0, f'API_Error: {msg[:80]}'
        except json.JSONDecodeError:
            return [], 0, 'PARSE_ERROR'

    try:
        data = json.loads(body)
    except json.JSONDecodeError:
        return [], 0, f'JSON_DECODE: {body[:200]}'

    items = data.get('items', [])
    total = data.get('total_count', 0)
    repos = []
    for r in items:
        if r.get('stargazers_count', 0) >= min_stars:
            repos.append({
                'name': r['full_name'],
                'stars': r['stargazers_count'],
                'url': r['html_url'],
                'desc': (r.get('description') or '')[:120],
                'lang': r.get('language') or 'N/A',
                'created': (r.get('created_at') or '')[:10],
                'updated': (r.get('pushed_at') or '')[:10],
                'topics': r.get('topics', []),
            })
    return repos, total, None

# ── 4. Run all 5 searches ──────────────────────────────────────────
all_findings = []
per_query = {}
rate_limited = False

for label, query in SEARCHES:
    repos, total, err = gh_search(query, HAS_TOKEN, MIN_STARS)
    per_query[label] = {'total': total, 'count': len(repos), 'error': err}
    all_findings.extend(repos)
    if err == 'RATE_LIMITED':
        rate_limited = True
    time.sleep(SLEEP_SEC)

# ── 5. Structured output ──────────────────────────────────────────
auth_label = f"{'token' if HAS_TOKEN else 'no token (60 req/h)'}"

print(f'=== GITHUB BATCH SEARCH ({auth_label}) ===')
print(f'Rate limited: {rate_limited}')
print(f'Date filter: >{PAST_7D}')
print()

for label, info in per_query.items():
    err_str = f'  [ERROR: {info["error"]}]' if info['error'] else ''
    print(f'  {label}: {info["total"]} total, {info["count"]} repos >= {MIN_STARS}⭐{err_str}')

print()
print(f'=== REPOS SORTED BY STARS ===')
all_findings.sort(key=lambda x: x['stars'], reverse=True)
for r in all_findings:
    topics_str = ', '.join(r['topics'][:4]) if r['topics'] else ''
    print(f'{r["stars"]:>6}⭐ {r["name"]}')
    print(f'       [{r["lang"]}] {r["desc"]}')
    print(f'       created: {r["created"]}  pushed: {r["updated"]}')
    if topics_str:
        print(f'       topics: {topics_str}')
    print()

if not all_findings:
    print('(no repos met the threshold)')
    # Check if ALL 5 queries genuinely returned 0 total_count
    all_zero = all(info['total'] == 0 and not info['error'] for info in per_query.values())
    if all_zero:
        print()
        print('⚠️  SUSPICIOUS: ALL 5 queries returned 0 total_count.')
        print('   This is likely a token/auth issue, not genuinely empty GitHub.')
        print('   Suggested action: fall back to individual terminal() calls')
        print('   without auth (60 req/h limit handles the full run).')

if rate_limited:
    print()
    print('WARNING: RATE LIMITED during batch.')
    print('Fall back to individual terminal() calls with 5s gaps.')
