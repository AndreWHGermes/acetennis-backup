# Agent Self-Improvement System

Полная система рейтингов, самообучения и оптимизации весов агентов.

## Architecture

```
3 источника оценок:
  Critic (0-10) → agent_ratings.json (EMA α=0.2)
  User (1-5)    → chains.json + feedback_history.json (EMA α=0.1)
  Quality (0-10)→ composite: critic×0.6 + efficiency×0.4

3 механизма улучшения:
  1. Self-referral     → agent → Scout при low rating
  2. Weight learning   → meta-agent корректирует веса
  3. Weekly review     → агенты пишут чему научились
```

## Files

| File | What |
|---|---|
| `/opt/data/state/agent_ratings.json` | Per-agent: critic_avg, quality_composite, consecutive_low |
| `/opt/data/state/feedback_history.json` | User ratings per chain |
| `/opt/data/state/weight_history.json` | Each voting: query, intent, weights, chain, scores |
| `/opt/data/state/lessons.json` | Agent lessons: what went wrong, what learned, applied |

## Tools

| Tool | Function |
|---|---|
| `/opt/data/tools/rating-system.py` | All rating operations |
| `/opt/data/tools/auto-self-improve.py` | Check agent before delegation |
| `/opt/data/scripts/weekly-self-review.py` | Weekly report (cron: Mon 10:00) |

## Thresholds

| Quality | Status | Action |
|---|---|---|
| ≥ 8.5 | ✅ Excellent | Continue |
| 7.0-8.4 | 👍 Good | Analyze errors |
| 5.0-6.9 | ⚠️ Acceptable | Improve weak areas |
| < 5.0 | 🔴 Poor | Self-referral to Scout |

Self-referral triggers: `quality < 5.0` OR `consecutive_low ≥ 2`
