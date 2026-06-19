# Deployment Options for Telegram Mini Apps

## The Core Requirement

**Telegram Mini Apps require HTTPS.** HTTP URLs are blocked by the Telegram WebView. There's no way around this.

## User's Publishing Needs

From actual conversation with the user, there are 4 distinct publishing needs:

| # | Need | Example | Solution |
|---|------|---------|----------|
| 1 | **Free test hosting** | Mini App demos, own experiments | Vercel or Quick Tunnel |
| 2 | **Client preview** | Show draft site to client before launch | Subdomain on own domain → Nginx |
| 3 | **Buy domain per client project** | Client wants official `tennis-club.ru` | API + Cloudflare → Nginx |
| 4 | **Connect client's existing domain** | Client already owns `site.com` | Point DNS to Cloudflare → server |

### Long-term Vision

- **Own portal domain** (e.g. `vishnya.ru`) — main landing page, listing services
- **Second-level subdomains** per project: `tennis.vishnya.ru`, `psych.vishnya.ru`
- **Client-facing domains**: `tennis-club.ru` → own domain, server still hosts it
- **Hermes should automate domain registration and DNS** for repeatable workflow

## Options Comparison

| Method | HTTPS | Free | Permanent URL | Complexity | Best For |
|--------|-------|------|---------------|------------|----------|
| **Cloudflare Tunnel (quick)** | ✅ Auto | ✅ | ❌ Changes on restart | ⭐ Very easy | Testing NOW, no domain |
| **Cloudflare Tunnel (named)** | ✅ Auto | ✅ | ✅ Need domain | ⭐⭐ Medium | Self-hosted services |
| **Vercel** | ✅ Auto | ✅ | ✅ `<project>.vercel.app` | ⭐ Easy | Quick deploys, static only |
| **Cloudflare Pages** | ✅ Auto | ✅ | ✅ `<project>.pages.dev` | ⭐ Easy | Static sites via GitHub |
| **Own domain + Cloudflare** | ✅ Auto | 🟡 ~$5-10/yr | ✅ `app.you.ru` | ⭐⭐ Medium | Production, business clients |
| **ngrok** | ✅ Auto | 🟡 40 req/min | ❌ Changes on restart | ⭐ Very easy | Testing only (not for clients) |
| **Nginx + Let's Encrypt** | ✅ Manual | ✅ | ✅ Your IP | ⭐⭐⭐ Hard | Must self-host, have domain |

## Cloudflare Tunnel (Recommended for Self-Hosted)

### Quick Tunnel (5-min test, no account needed)

Install:
```bash
# Debian/Ubuntu
curl -L https://github.com/cloudflare/cloudflared/releases/latest/download/cloudflared-linux-amd64.deb -o /tmp/cloudflared.deb
sudo dpkg -i /tmp/cloudflared.deb

# Verify
cloudflared version
```

Run (one-liner, no config):
```bash
cloudflared tunnel --url http://localhost:8080 --no-autoupdate
```

Output:
```
Your quick Tunnel has been created! Visit it at:
https://resist-gathering-naples-ready.trycloudflare.com
```

The URL is printed once at startup. Keep the tunnel running as a background process. The URL changes every restart — use named tunnels for permanent URLs.

**Important:** `cloudflared tunnel --url` creates a trycloudflare.com subdomain. These have no uptime guarantee but are fine for testing.

### Named Tunnel (permanent URL, requires Cloudflare account)

```bash
# Login to Cloudflare
cloudflared tunnel login

# Create tunnel
cloudflared tunnel create my-mini-app

# Route DNS
cloudflared tunnel route dns my-mini-app mini-app.yourdomain.com

# Create config
cat > ~/.cloudflared/config.yml <<EOF
url: http://localhost:8080
tunnel: <tunnel-uuid>
credentials-file: ~/.cloudflared/<tunnel-uuid>.json
EOF

# Run as service
sudo cloudflared service install
```

## Vercel

```bash
npm i -g vercel
cd /opt/data/mini-app
vercel --prod
```

Result: `https://project-name.vercel.app` — HTTPS automatically.

Free tier: 100GB bandwidth/mo. One command deploy.

## ngrok (Testing Only)

```bash
wget https://bin.equinox.io/c/bNyj1mQVY4c/ngrok-v3-stable-linux-amd64.tgz
tar xvf ngrok-v3-stable-linux-amd64.tgz
sudo mv ngrok /usr/local/bin/
ngrok http 8080
```

Output: `https://abc123.ngrok.io -> http://localhost:8080`

Free tier: 40 connections/min, URL changes each restart.

## Permission Troubleshooting (Local Nginx)

nginx runs as `www-data` — cannot traverse `drwx------` paths:

```bash
# Diagnose: check each path segment
namei -l /opt/data/mini-app/index.html

# Problem example:
# drwx------ hermes   hermes   data     ← www-data can't pass through!
# drwxr-xr-x www-data www-data mini-app
# -rw-r--r-- www-data www-data index.html

# Fix: Copy files to nginx-accessible location (most reliable)
sudo mkdir -p /var/www/html/mini-app
sudo cp /opt/data/mini-app/* /var/www/html/mini-app/
sudo chown -R www-data:www-data /var/www/html/mini-app

# Then point nginx to /var/www/html/mini-app
```

### Nginx Config Template

```nginx
server {
    listen 8080;
    server_name _;
    root /var/www/html/mini-app;
    index index.html;
    location / {
        try_files $uri $uri/ =404;
    }
}
```

## BotFather Domain Registration

After deploying the Mini App to any HTTPS URL, you MUST register the domain:

1. Open @BotFather
2. `/setdomain` → select your bot → send the domain (e.g. `resist-gathering-naples-ready.trycloudflare.com`)
3. OR: `/mybots` → select bot → Bot Settings → Menu Button → configure URL

Without this step, the button appears but Telegram refuses to open the WebView.

## Choosing a Strategy — Decision Tree

```
Do you have a domain?
├── NO → Is this a quick test?
│   ├── YES → Cloudflare Quick Tunnel (5 min)
│   └── NO  → Vercel (free, permanent URL)
└── YES → Do you need a server-side backend?
    ├── YES → Cloudflare Named Tunnel → Nginx
    └── NO  → Cloudflare Pages (static, via GitHub)
```

## Future Automation Idea

User expressed interest in having Hermes automatically:
- Register domains via registrar API (reg.ru, nic.ru)
- Configure DNS on Cloudflare
- Deploy sites to subdomains
- Wire HTTPS automatically

This requires: registrar API key + Cloudflare API token + a deploy automation skill.
