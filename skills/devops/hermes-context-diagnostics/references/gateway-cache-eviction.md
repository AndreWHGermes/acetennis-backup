# Gateway Agent Cache Eviction

## The problem

The Hermes gateway maintains an in-memory LRU cache of active AIAgent sessions (`_agent_cache`). When a cached agent has been idle too long, it is evicted. On the user's next message, a **brand-new session** is created with no conversation history — the agent "forgets" everything.

This is THE most common cause of "Hermes не помнит контекст".

## Diagnosis

Look for this in gateway logs:
```
Agent cache idle-TTL evict: session=agent:main:telegram:dm:399924132 (idle=3677s)
```

The `idle=3677s` means the session was idle for ~1 hour before eviction.

## The constant

In `/opt/hermes/gateway/run.py`:

```python
_AGENT_CACHE_IDLE_TTL_SECS = 3600.0  # evict agents idle for >1h
```

This constant is **not configurable via config.yaml** — it must be changed in source code.

Change to 24 hours:
```python
_AGENT_CACHE_IDLE_TTL_SECS = 86400.0  # evict agents idle for >24h
```

## The related config — SessionResetPolicy

Separate from the agent cache, the session store has its own reset policy in `gateway/config.py`:

| Parameter | Default | Meaning |
|-----------|---------|---------|
| `mode` | `"both"` | Reset trigger: daily, idle, both, or none |
| `idle_minutes` | `1440` | Idle timeout before reset (24h) |
| `at_hour` | `4` | Daily reset hour (4 AM local) |

The default idle_minutes (1440) already allows 24h — the *agent cache* was the bottleneck at 1h. Increasing `_AGENT_CACHE_IDLE_TTL_SECS` to match or exceed the reset policy idle timeout resolves the eviction issue.

## Full fix

1. Edit `/opt/hermes/gateway/run.py`: change `_AGENT_CACHE_IDLE_TTL_SECS` from 3600 to 86400
2. Restart gateway: `/opt/hermes/.venv/bin/hermes gateway restart`
3. Verify: check logs for "idle=86400" or no eviction within the first 24h
