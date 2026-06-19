# Dashboard Live Data Sync Pipeline

## Architecture

```
┌─────────────────────────────────────────────────────────────┐
│  CRON (every 5 min)                                         │
│  ┌──────────────────────┐                                   │
│  │ collect-metrics.py   │  Reads /proc, checks ports,       │
│  │ (no_agent=true)      │  counts WP articles               │
│  └────────┬─────────────┘                                   │
│           │ writes                                          │
│           ▼                                                 │
│  /opt/data/dashboard-data.json  ← static fields preserved   │
│           │                                                 │
│           │ sshpass → host                                  │
│           ▼                                                 │
│  /var/www/dashboard/data.json   ← served by Caddy            │
│                                                             │
│  DASHBOARD (browser)                                        │
│  ┌──────────────────────┐                                   │
│  │ fetch('/office/      │  Every 60 sec auto-refresh        │
│  │   data.json')        │  Indicator: 🟢 live / 🔴 offline  │
│  └──────────────────────┘                                   │
└─────────────────────────────────────────────────────────────┘
```

## Key Files

| File | Purpose |
|------|---------|
| `/opt/data/scripts/collect-metrics.py` | Collector: RAM, disk, CPU, demons, ports, WP articles |
| `/opt/data/dashboard-data.json` | Master data file (static + dynamic fields) |
| `/var/www/dashboard/data.json` | Deployed copy served by Caddy |
| `/opt/data/dashboard-project/index.html` | Dashboard HTML/JS |

## How to Update Static Fields

Static fields (agents, toolGroups, connectionGroups, members, projects, kanban) are preserved by the collector across runs. To update them:

```python
import json
with open('/opt/data/dashboard-data.json') as f:
    data = json.load(f)
# Modify fields
data['kanban']['done'].append({...})
data['projects'][0]['pct'] = 45
# Save
with open('/opt/data/dashboard-data.json', 'w') as f:
    json.dump(data, f, ensure_ascii=False, indent=2)
```

Then run the collector to deploy:
```bash
python3 /opt/data/scripts/collect-metrics.py
```

## Collector: What Gets Updated Every Tick

| Field | Source | Method |
|-------|--------|--------|
| `server.ram` | `/proc/meminfo` | MemTotal - MemAvailable |
| `server.disk` | `df -BG /` | Parse output |
| `server.cpu` | `/proc/loadavg` + `nproc` | load / cores * 100 |
| `server.uptime` | `uptime -p` | Parse |
| `server.demons[]` | `ss -tlnp` | Check each port |
| `server.ports[]` | `ss -tlnp` | Check each port |
| `stats[0].value` | WordPress REST API | `curl /wp-json/wp/v2/posts` |
| `generated` | `datetime.now()` | Timestamp |

## Cron Setup

```bash
hermes cron create dashboard-sync \
  --script collect-metrics.py \
  --schedule 5m \
  --no-agent \
  --repeat forever
```

Script must be in `~/.hermes/scripts/` (symlink from actual location).

## Dashboard JS: Key Pattern

```javascript
var D = null;

function loadData(callback) {
  fetch('/office/data.json?_=' + Date.now())
    .then(r => r.json())
    .then(data => {
      D = data;
      if (callback) callback();
      // Update status indicator
    })
    .catch(() => { /* show offline */ });
}

// Init: load data THEN render
loadData(function() {
  switchTab(savedTabId);
});

// Auto-refresh
setInterval(function() {
  loadData(refreshCurrentTab);
}, 60000);
```

## Pitfalls

1. **Collector overwrites static fields** — The collector script must preserve fields it doesn't generate (agents, toolGroups, kanban, etc.) by loading the base file and merging. Use `base.get(field, default)` for every static field.

2. **Token masking in data files** — Tokens in `dashboard-data.json` will be masked (e.g. `875...zRAg`). The dashboard renders tokens for display only, not for API calls.

3. **Demon detection from inside container** — Checking ports with `ss` inside the Docker container won't see host-mapped ports. For accurate demon status, either SSH to host or use a static manifest with manual status flags.

4. **Caddy file serving** — Data files must be placed in a directory Caddy serves. `hermes.91.132.57.16.nip.io:8085` serves from `/var/www/dashboard/`.
