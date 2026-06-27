# Cost Tracking Setup for Daily Reports

The `daily-report.sh` script currently has `No cost data available yet` hardcoded. To make the report useful, cost tracking infrastructure needs to be built.

## What the Script Expects

The script's "Стоимость по задачам" section expects real data from somewhere. Options:

### Option A: JSON state file
Add a cost accumulator file at `~/.hermes/data/costs.json`:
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

### Option B: SQLite database
Add a `~/.hermes/data/costs.db` with a `usage_log` table:
- `id`, `session_id`, `model`, `tokens_in`, `tokens_out`, `cost_usd`, `task_label`, `created_at`

### Option C: Append-only log
Each Hermes tool call logs to `~/.hermes/data/usage.log`:
```
2026-06-25T10:15:00|session_abc|deepseek-v4-flash|1500|300|0.003|code-review
```

## Updating the Script

Once data is available, modify `daily-report.sh` to:
1. Read cost data from the chosen source
2. Aggregate by task label
3. Compute totals and percentages
4. Output in the expected format (Markdown table + summary line)

## Data Collection Points

Cost data can be collected at:
- **Hermes tool calls** — each `terminal`, `read_file`, etc. involves model token usage
- **Provider API responses** — DeepSeek/OpenAI/etc. return `usage` in their response
- **Cron callback URLs** — if the cron system webhooks with usage stats

## Pitfalls

- Don't rely on the session DB for cost data — sessions are text, not structured usage metrics
- Provider usage APIs may have latency — batch updates, don't query live
- Currency: store in USD, convert to RUB at report time using the live exchange rate
