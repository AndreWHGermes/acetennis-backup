# Stair Bot (@Stairsmaster_bot) — Project State

⚠️ **PROJECT ON PAUSE since 04.06.2026.** Do not code without user saying "подготовься".

## Directories & Paths

| Resource | Path |
|----------|------|
| Bot code | `/opt/data/stair_bot/` |
| Mini App static | `/var/www/html/stair-mini-app/index.html` |
| Nginx config | `/etc/nginx/sites-available/stair-mini-app` (port 8081) |
| Log file | `/var/log/stairsmaster.log` |
| Test cases | `/opt/data/stair_bot/tests/test_cases.py` |
| Rules DB | `https://expobaza.yonote.ru/doc/baza-pravil-raschyota-lestnic-jSX5R0wAfF` |
| Excel files | `/opt/data/stair_bot/data/` (reference only) |

## File Structure

```
/opt/data/stair_bot/
├── main.py                  # Entry point, polling
├── config.py                # Bot token (env variable)
├── handlers/
│   ├── survey.py            # FSM: 3 замеры → 3D → сегмент → опции → смета
│   └── common.py            # /start, /help
├── states/
│   └── states.py            # FSM states
├── keyboards/
│   └── main.py              # Reply keyboards (NO WebApp button)
├── utils/
│   ├── stair_math.py        # Blondel, angle, critical point
│   ├── pricing.py           # 11 materials, exact Excel formulas
│   └── svg_drawing.py       # SVG generator
├── tests/
│   ├── __init__.py
│   ├── test_cases.py        # Training test cases
│   ├── test_stair_math.py   # (stub)
│   └── test_pricing.py      # (stub)
└── TZ.md
```

## Infrastructure Stack

- **Bot**: aiogram 3.x, polling (not webhook)
- **Mini App**: Three.js + Canvas 2D, static HTML
- **Nginx**: port 8081 → `/var/www/html/stair-mini-app/`
- **HTTPS**: Cloudflare Tunnel (ephemeral trycloudflare.com URL)
- **Mini App URL**: last known — `cornwall-reward-debian-dream.trycloudflare.com` (may be dead)

## Key Commands

### Restart bot (one-liner)
```bash
pkill -f "main.py" 2>/dev/null; sleep 1; cd /opt/data/stair_bot && nohup uv run python3 main.py > /var/log/stairsmaster.log 2>&1 & sleep 3; tail -5 /var/log/stairsmaster.log
```

### Check tunnel health
```bash
curl -s -o /dev/null -w '%{http_code}' http://localhost:8081/  # Nginx
```

### Recreate tunnel (if dead)
```bash
pkill -f cloudflared 2>/dev/null; sleep 1
nohup cloudflared tunnel --url http://localhost:8081 > /var/log/cloudflared.log 2>&1 &
sleep 3
grep -oP 'https?://[a-z-]+\.trycloudflare\.com' /var/log/cloudflared.log | tail -1
```

## Known Issues

1. **Stair type selection inaccurate** — `suggest_stair_type()` too simple (shaft_width/2), needs expert rules from Yonote. Fix: load rules, add test cases, tune algorithm.
2. **Mini App 404 on tunnel expiry** — Cloudflare Tunnel is ephemeral. Fix: check with `curl http://localhost:8081/`, recreate if dead.
3. **No real projects database yet** — planned as stair-kb-bot (archivist bot).

## Learning Plan (when project resumes)

1. User provides dimensions → bot calculates → user corrects → test case saved
2. Build up 20-30 verified test cases
3. Tune algorithm to pass all test cases
4. Then build stair-kb-bot (photo/PDF upload → database → similarity search)
