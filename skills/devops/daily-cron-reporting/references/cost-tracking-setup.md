# Cost Tracking — Current State

## Querying state.db (WORKING — use this now)

The Hermes `state.db` sessions table already has cost tracking columns populated by the provider layer. This is the **primary data source** for cost queries today. See `references/cost-query-patterns.md` for ready-to-use SQL queries.

Schema: sessions table has `estimated_cost_usd`, `actual_cost_usd`, `input_tokens`, `output_tokens`, `cache_read_tokens`, `cache_write_tokens`, `tool_call_count`, `source`, `model`, `title`.

Known limitation: only `deepseek-v4-pro` sessions have `estimated_cost_usd` populated. Flash sessions show $0 but have real token counts.

## Future: Dedicated cost accumulator (when state.db isn't enough)

If you outgrow state.db (need per-tool-call granularity, real-time billing, cross-profile aggregation), build one:

### Option A: JSON state file
```json
{
  "tasks": [
    {
      "name": "Тема задачи",
      "calls": 42,
      "tokens_in": 250000,
      "tokens_out": 45000,
      "cost_usd": 0.85,
      "models": ["deepseek-v4-flash", "claude-sonnet-4"]
    }
  ],
  "total_calls": 42,
  "total_tokens": 295000,
  "total_cost_usd": 0.85
}
```

### Option B: Append-only usage log
```
2026-06-25T10:15:00|session_abc|deepseek-v4-flash|1500|300|0.003|code-review
```

## Updating the Script

Once the cost-accumulator infra is ready, modify `daily-report.sh` to read from it. Until then, the script is a stub — query state.db directly in the report agent.

## Pitfalls

- Don't rely on the session DB only for per-tool-call granularity — it has session-level aggregates, not per-call
- Provider usage APIs may have latency — batch updates, don't query live
- Currency: store in USD, convert to RUB at report time using the live exchange rate
- Cache token costing varies by provider — not all providers discount cache reads equally
