# HTTPS via nip.io + Let's Encrypt (free HTTPS without a real domain)

## When to use

The server has a public IP (e.g., `91.132.57.16`) but no real domain. Telegram Mini App requires HTTPS. Use `nip.io` — a free wildcard DNS service that resolves `*.IP.nip.io` to that IP.

Has been tested with: **Let's Encrypt** (certbot via snap) — works.

## Setup

```bash
# 1. Install certbot via snap (system apt certbot has broken pyOpenSSL on Ubuntu 22.04)
snap install certbot --classic

# 2. Request certificate (uses --nginx plugin, modifies nginx config automatically)
/snap/bin/certbot --nginx -d lifeos.91.132.57.16.nip.io --non-interactive \
  --agree-tos -m admin@example.com

# 3. Certbot adds to nginx config:
#    - listen 443 ssl;
#    - ssl_certificate /etc/letsencrypt/live/.../fullchain.pem
#    - ssl_certificate_key /etc/letsencrypt/live/.../privkey.pem
#    - HTTP→HTTPS redirect for the nip domain
#    - Auto-renewal timer
```

## Result

```
https://lifeos.91.132.57.16.nip.io/lifeos/  →  nginx reverse proxy → localhost:7777
```

## Pitfalls

### 1. Old certbot via apt breaks
Ubuntu 22.04's `certbot` (apt package) has a known pyOpenSSL compatibility issue. Install via snap instead.

### 2. Only `.nip.io` and `.sslip.io` work
`xip.io` is deprecated and Let's Encrypt may reject it. Test DNS resolution first:
```bash
host lifeos.YOUR_IP.nip.io
# → lifeos.YOUR_IP.nip.io has address YOUR_IP
```

### 3. Auto-renewal
Snap-installed certbot sets up a systemd timer automatically. Verify:
```bash
systemctl list-timers | grep certbot
```

### 4. nginx config gets modified
Certbot's `--nginx` plugin modifies the existing nginx config. After certbot, verify that custom locations (`/api/`) are still present in the SSL server block. If not, add them manually and `nginx -s reload`.

## Alternative: sslip.io

```bash
/snap/bin/certbot --nginx -d lifeos.YOUR_IP.sslip.io ...
```

Same setup, different DNS wildcard provider. Both work with Let's Encrypt.
