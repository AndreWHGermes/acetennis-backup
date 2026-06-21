---
name: rapid-info-site
description: Build and deploy temporary single-page informational sites — events, trips, group gatherings. One HTML file, Neon Lab style, Yandex Maps, Caddy + nip.io deployment.
version: 1.0.0
---

# Rapid Informational Site

Single-page micro-sites for temporary events (trips, meetups, group gatherings). One self-contained HTML file with inline CSS/JS, deployed to a Caddy server in under 5 minutes.

## When to Use

- Group trip/event info page (schedule, map, participants, gear list)
- Temporary event landing that only needs to live a few days
- Any informational page where WordPress/React is overkill
- User says "сделай временный сайт", "информационная страница", "сайт для похода/мероприятия"

## Style Reference

Default style: **Neon Lab** palette (from robotgo reference site).

```css
:root {
  --bg: #fafafa;
  --surface: #ffffff;
  --primary: #ff3e6c;
  --secondary: #7c4dff;
  --accent: #00e5ff;
  --text: #1a1a2e;
  --subtext: #6b7280;
  --border: #e5e7eb;
  --radius-lg: 24px;
  --radius-md: 16px;
  --radius-sm: 12px;
  --gradient-hero: linear-gradient(135deg, #ff3e6c 0%, #7c4dff 50%, #00e5ff 100%);
  --gradient-btn: linear-gradient(135deg, #ff3e6c, #7c4dff);
}
```

Fonts: **Manrope** (body) + **Space Grotesk** (headings) from Google Fonts.

Card pattern: white surface, `box-shadow: 0 1px 3px rgba(0,0,0,.04), 0 1px 2px rgba(0,0,0,.06)`, border-radius 16-24px, hover lift effect (`translateY(-4px)`).

Buttons: pill-shaped (`border-radius: 50px`), gradient background, hover shadow glow.

## Sections Template

Typical structure for an event site:

1. **Header** — fixed, glassmorphism (`backdrop-filter: blur(20px)`), nav links to sections
2. **Hero** — date badge + title + description + CTA buttons, split layout (text left, image right)
3. **Map** — Yandex Maps widget iframe with all points (see reference below)
4. **Schedule** — vertical timeline with time circles
5. **Route/locations** — card grid for points of interest
6. **Gear list** — card grid for what to bring
7. **Participants** — card grid of people/groups + total counter
8. **CTA footer** — gradient banner with contact info

Mobile: single-column, nav hidden, hero image stacks above text.

## Yandex Maps Embedding

See `references/yandex-maps-widget.md` for the complete format, including multi-point embedding with color-coded markers.

## Deployment

### Step 1: Create the HTML file

Single file with all CSS in `<style>` and all JS in `<script>` at the bottom. No external dependencies except Google Fonts.

Keep it at `/opt/data/<project>/index.html`.

### Step 2: Add Caddy block on the host

```bash
# SSH to host and add a nip.io block for instant access
ssh root@91.132.57.16
mkdir -p /var/www/<project>
```

Add to `/etc/caddy/Caddyfile`:
```
<project>.91.132.57.16.nip.io {
    tls internal
    root * /var/www/<project>
    file_server
}
```

Reload: `caddy reload --config /etc/caddy/Caddyfile`

### Step 3: Deploy

```bash
# Copy to host
sshpass -p '<pass>' scp index.html root@91.132.57.16:/var/www/<project>/

# Fix permissions if needed
ssh root@91.132.57.16 "chmod 644 /var/www/<project>/index.html"
```

### Step 4: Iterate

Each update: edit local file → scp to host. No restart needed — Caddy serves static files.

## Pitfalls

- **DNS for real domains**: Reg.ru API cannot add A-records for non-reseller accounts after zone mutations (persistent `NO_PARAM` bug). Use nip.io domains for instant access, or ask user to add the record via Reg.ru web panel.
- **TLS internal**: Caddy with `tls internal` uses self-signed certs. Some mobile browsers block these. Use port 8085 HTTP as fallback: `http://91.132.57.16:8085/<project>/`.
- **File permissions**: scp may create files with 600 perms. Caddy (running as root) can read them, but chmod 644 is safer.
- **Yandex Maps iframe**: The `whatshere` parameter sometimes breaks with multiple points. Use plain `ll` + `z` + `pt` format instead.

## Verification

After deployment, open `http://91.132.57.16:8085/<project>/` in a browser. Check:
- All sections render
- Map loads with all markers
- Mobile layout works (use browser devtools responsive mode)
- Timeline and cards have correct content
