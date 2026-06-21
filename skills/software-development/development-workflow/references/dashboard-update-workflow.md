# Dashboard Update Workflow

After any significant system change (new agent created, project milestone reached, product delivered), update the Business Machine dashboard.

## Data Structure

Dashboard data lives in `/opt/data/dashboard-data.json` (local) and is deployed to `/var/www/dashboard/data.json` on the host.

## Key Fields

| Field | Auto-updated? | Description |
|-------|--------------|-------------|
| `server.ram/disk/cpu` | ✅ Every 5 min | Hardware metrics via collector |
| `server.demons` | ✅ Every 5 min | Port-based + cron-based daemon checks |
| `server.ports` | ✅ Every 5 min | Port listening status (container + host) |
| `server.uptime` | ✅ Every 5 min | System uptime |
| `stats` | 🔶 Partially | Articles count auto; others manual |
| `agents` | 🔒 Preserved | Manual update needed for new agents |
| `products` | 🔒 Preserved | Manual update when product shipped |
| `kanban` | 🔒 Preserved | Manual update when tasks change |
| `projects` | 🔒 Preserved | Manual update for progress changes |
| `masterChecklist` | 🔒 Preserved | Manual update for completed items |
| `progress` | 🔒 Preserved | Manual update for phase changes |

🔒 = Collector preserves from base data but doesn't auto-update values
✅ = Collector auto-detects

## The Collector

Script: `/opt/data/scripts/collect-metrics.py`

**⚠️ CRITICAL: New top-level fields MUST be added to the preservation list.** The collector rebuilds `data.json` from scratch on each tick. It ONLY preserves fields explicitly listed under `# Static fields from base`:

```python
"products": base.get("products", []),  # ← add new fields HERE
```

Without this, any new field added to `dashboard-data.json` is silently deleted on the next collector tick.

**Port checking gotcha:** The collector runs inside a Docker container. Docker-forwarded ports (8642, 8760) are NOT visible via `ss -tlnp` inside the container. The `check_port()` function must SSH to the host to check these:

```python
def check_port(port):
    out = run(f"ss -tlnp | grep ':{port} ' ...")     # container
    if out: return True
    out = run(f"sshpass ... ssh {HOST} \"ss -tlnp ...\"")  # host
    return bool(out)
```

## Deployment

### Via collector (preferred)
```bash
python3 /opt/data/scripts/collect-metrics.py
```
This validates JSON, saves locally, and deploys via SSH to the host.

### Manual deploy
```bash
cat /opt/data/dashboard-data.json | \
  sshpass -p '@ceTenn1s' ssh root@91.132.57.16 \
  "cat > /var/www/dashboard/data.json"
```

### Verify
```bash
sshpass -p '@ceTenn1s' ssh root@91.132.57.16 \
  "curl -s http://localhost:8085/office/data.json | python3 -c 'import json,sys; d=json.load(sys.stdin); print(len(d.get(\"products\",[])), \"products\")'"
```

## Cron

```bash
hermes cron create "every 5m" --name "dashboard-sync" --script "collect-metrics.py" --no-agent --deliver local
```

Creates a no-agent cron job that runs the collector script every 5 minutes. Script must be at `~/.hermes/scripts/collect-metrics.py`.

## URL Gotcha

Dashboard files are at `/var/www/dashboard/` but the URL is `/office/`. A symlink is needed on the host:
```bash
ssh root@91.132.57.16 "ln -sf /var/www/dashboard /var/www/office"
```

## Adding a New Agent to Dashboard

1. Add agent entry to `"agents"` array in `dashboard-data.json`
2. Add category to `"agentCategories"` if new
3. Add daemon entry in collector's `get_demons()` if it has a port
4. Run collector to deploy
5. Verify: `ssh root@91.132.57.16 "curl -s http://localhost:8085/office/data.json | python3 -c '...'"` shows correct agent count
