# Dashboard Data Collector Pitfalls

## The preservation list trap

The collector script (`collect-metrics.py`) rebuilds `data.json` from scratch each tick. It preserves only explicitly listed fields:

```python
"products": base.get("products", []),  # Must be in this list
```

**If you add a new top-level field to `dashboard-data.json` but forget to add it to the collector → field is silently deleted on next tick.**

Symptom: tab renders empty, but local `dashboard-data.json` has the data.

Fix: add the field to the collector's `# Static fields from base` section, then run collector manually.

## Port checking across Docker boundary

The collector runs INSIDE a Docker container. Host-forwarded ports (8642, 8760) are invisible to `ss -tlnp` inside the container.

Fix: SSH to host for port checks.

```python
def check_port(port):
    out = run(f"ss -tlnp | grep ':{port} ' ...")     # container
    if out: return True
    out = run(f"sshpass ... ssh {HOST} 'ss -tlnp ...'")  # host
    return bool(out)
```

## URL/filesystem mismatch

Dashboard files: `/var/www/dashboard/`
URL: `/office/`
Caddy serves from `/var/www/`

Requires symlink on host: `ln -sf /var/www/dashboard /var/www/office`

## Cron gotcha

`cronjob` tool may create jobs on wrong profile. Use CLI instead:

```bash
hermes cron create "every 5m" --name "dashboard-sync" --script "collect-metrics.py" --no-agent --deliver local
```

Script must be at `~/.hermes/scripts/<name>`.

## Dashboard update after system changes

After creating a new agent or product:
1. Update `dashboard-data.json` — add agent/product entry
2. If new data field added → add to collector preservation list
3. Run collector manually to deploy
4. Verify via SSH: `curl -s http://localhost:8085/office/data.json | python3 -c "..."`