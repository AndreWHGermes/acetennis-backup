# Worked Example: Sablino Caves Site on Port 8086

## Context

24 June 2026. User asked to find the Sablino caves site (created in a previous session about a cave expedition) and make it accessible on a separate port for sharing.

## What Was Found

The site already existed at `/var/www/sablino/` on the **host** filesystem, with Caddy already configured to serve it:

```
http://:8086 {
    root * /var/www/sablino
    file_server
}
```

Also configured on subdomains:
- `sablino.91.132.57.16.nip.io` with `tls internal` (self-signed cert)
- `sablino.spbstairs.info` (TLS fails due to fake email)

## The Mistake

First attempted to start Caddy inside the Docker container on port 8086:
```
caddy respond "*" --port 8086
```
This failed because **the Hermes container has NO Docker port mappings** — any service started inside on any port is invisible from outside.

## Correct Approach

1. Skip container-internal servers entirely
2. Check host Caddyfile: `cat /etc/caddy/Caddyfile`
3. Verify it already serves the content on port 8086
4. Test from container: `curl -sI http://91.132.57.16:8086/` → 200 OK
5. Test from host: `ssh root@172.17.0.1 "curl -sI http://localhost:8086/"` → 200 OK
6. Test from external sandbox browser: `browser_navigate(url="http://91.132.57.16:8086/")` → loads correctly

## The "Link Doesn't Work" Debugging

User reported link didn't work. Debugging process:
1. Internal curl → 200 OK (site works inside)
2. Host curl → 200 OK (site works on host)
3. Check nftables → no firewall blocking port 8086
4. Check Docker ports → no port mappings (but using host Caddy, so irrelevant)
5. Sandbox browser → loaded successfully with full content
6. Took screenshot → sent to user as MEDIA to prove it works

Conclusion: site was accessible. User's browser or ISP likely blocked HTTP on non-standard port. Sent screenshot as proof + asked to try incognito mode.

## Site Details

- URL: `http://91.132.57.16:8086/`
- Size: 99 KB (single HTML file)
- Content: Sablino caves expedition page from 20 June 2026
  - Interactive Leaflet map with 6 base points
  - 5 cave buttons (Жемчужная, Санта-Мария, Штаны, Графский грот, Тупички)
  - Schedule and route info
  - 8-image photo gallery (clickable)
  - Collapsible sections (legends, history)
  - Participant list and contact info
  - Telegram group link
  - Chinese language toggle button
- Server: 91.132.57.16, Caddy v2.11.3
- Port 8086 is plain HTTP (no TLS)
