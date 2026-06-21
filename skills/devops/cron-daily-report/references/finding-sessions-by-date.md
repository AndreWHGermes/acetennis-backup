# Finding Sessions by Date — Fallback Techniques

When `session_search()` returns sessions from the wrong date or misses the bulk of activity, use
direct log grep as a fallback. This is especially important when 90%+ of activity falls into
«Прочие диалоги» and you need to name those topics manually.

## 1. Extract all session IDs for a specific date

```bash
grep -oP '\[(20260619_\d{6}_[a-f0-9]+|cron_[a-f0-9_]+)\]' \
  /opt/data/logs/agent.log.1 | \
  sed 's/^\[//;s/\]$//' | sort -u
```

## 2. Count API calls per human session

```bash
grep 'API call' /opt/data/logs/agent.log.1 | \
  grep -oP '\[20260619_\d{6}_[a-f0-9]+\]' | \
  sort | uniq -c | sort -rn | head -25
```

This reveals the main session (the one with 2000 calls) vs helper subagent sessions (10–50 calls).

## 3. Extract first messages (history=0) for all sessions on that date

```bash
grep -E '\[20260619_' /opt/data/logs/agent.log.1 | \
  grep "msg='" | grep 'history=0 ' | \
  sed 's/.*msg=//' | head -30
```

The `history=0` filter ensures you get the user's opening message — the one that best describes
what the session was about.

## 4. Search by first-message keywords using session_search

Once you know the topics from grep (e.g. «пещеры», «подоконник», «дашборд»), search with those
keywords in `session_search()` to get the full narrative for the activity summary:

```
session_search(query="пещер OR саблино OR туризм")
session_search(query="подоконник OR loft OR прайс")
session_search(query="дашборд OR dashboard OR продукт")
```

## Why FTS5 misses date queries

`session_search(query="20260619")` returns zero results because FTS5 tokenizes dates as numbers,
not as matching tokens. This is a known pitfall in the skill — use topic keywords or the grep
fallback instead.
