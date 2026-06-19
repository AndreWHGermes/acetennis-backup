# Hermes Web Dashboard — Deployment & Access

Hermes Agent includes a built-in web dashboard (`hermes dashboard`) that provides
visual management of sessions, models, cron, skills, profiles, Kanban, config, and API keys.

## Quick Start

```bash
# Start dashboard on container
/opt/hermes/.venv/bin/hermes dashboard \
  --skip-build \        # Use prebuilt dist (hermes_cli/web_dist/)
  --port 9119 \
  --host 0.0.0.0 \
  --no-open \
  --insecure            # Required for non-loopback binds
```

Prebuilt dist lives at: `/opt/hermes/hermes_cli/web_dist/`

## Caddy Proxy — Port Selection Pitfall

**Critical:** Caddy treats any port used in a `tls internal` block as HTTPS globally.
If you proxy the dashboard on port 8080 and another site block has `tls internal`
on port 8080, Caddy will reject plain HTTP with: "Client sent an HTTP request to an HTTPS server."

**Solution:** Use a port NOT used by any `tls internal` block. On our server:
- Port 8080: used with `tls internal` by n8n and budibase → conflicts
- Port 8085: no TLS blocks → WORKS

### Working Caddy block:

```
# Global: disable HTTP→HTTPS redirect for dashboard port
{
    auto_https disable_redirects
}

# Dashboard on clean port
http://hermes.91.132.57.16.nip.io:8085 {
    reverse_proxy 172.17.0.3:9119
}
```

## Yandex Browser Warning

Yandex Browser's "Нейропротект" feature blocks self-signed certificates
(ERR_CERT_AUTHORITY_INVALID). Solution: serve dashboard on plain HTTP on a
separate port — NOT on HTTPS with `tls internal`. Chrome/Edge accept
self-signed certs after user clicks "Proceed anyway", but Yandex blocks
them entirely.

## Dashboard Features

| Tab | What |
|-----|------|
| SESSIONS | All sessions with model, message count, timestamps |
| MODELS | Model management |
| LOGS | Log viewer |
| CRON | Cron job management (visual) |
| SKILLS | Skill management |
| PLUGINS | Plugin management + Kanban tab |
| PROFILES | Profile creation/management (HR department!) |
| CONFIG | Config editor |
| KEYS | API key management |
| DOCS | Documentation links |

Gateway status, active sessions counter, restart/update buttons, theme switcher.
Version shown in sidebar (v0.15.1).

## Future: Proper SSL

When spbstairs.info DNS is fixed (A-record → 91.132.57.16):
1. Add `office.spbstairs.info` to Caddy
2. Caddy auto-gets Let's Encrypt certificate
3. No more browser warnings
