---
name: domain-registration
description: "Register, configure, and manage domain names and DNS. Covers registrar choice, API keys, DNS setup, subdomains, and SSL certificates."
related_skills: [regru-domain-management, domain-seo-setup-guide]
---

# Domain Registration Skill

Use when the user needs to register a new domain, configure DNS to point to a server, create subdomains, or set up SSL.

## User Preferences (Андрей — stair builder project)

- **Registrar**: Reg.ru (account: magilanss80@gmail.com). Timeweb API requires support ticket — use Reg.ru instead.
- **Domain zone**: prefer `.com`, `.info`, or `.su`. Avoid `.ru` / `.рф` zones — they require Gosuslugi identification from September 2026.
- **Hosting**: ALL sites go on the user's own server (91.132.57.16). Do NOT buy hosting packages from the registrar.
- **Subdomains**: free to create, no extra cost. Just add DNS A-record pointing to the server IP.
- **Workflow**: user registers at registrar → user confirms email → user creates account + sets alternative password for API → agent gets creds → agent registers domain via API → agent configures DNS → agent sets up Caddy on the server.
- **User account for API**: email: `magilanss80@gmail.com` (owned by Андрей, he grants full use). Password stored in Vault `regru_account`. Alternative password (for API auth) also stored there.
- **2FA / Gosuslugi**: do NOT register .ru / .рф domains — they require Gosuslugi from Sept 2026. Use .com / .info / .su instead.

## Registrars Compared

| Registrar | .com price | API via alt password | Russian cards | Notes |
|-----------|-----------|---------------------|---------------|-------|
| **Reg.ru** | ~1100 ₽/год | ✅ Alt password in Settings → API | ✅ | Good docs, mature. Use for this project |
| **2domains** | ~1000 ₽/год | ✅ | ✅ | **DEAD as of Dec 2024** — transferred accounts to Reg.ru |
| **Beget** | ~1200 ₽/год | ✅ | ✅ | User knows it, has existing account. Good alternative |
| **Timeweb** | ~1000 ₽/год | ❌ Only via support ticket | ✅ | Avoid for domain registration. 14K balance exists but no API without ticket |
| **GoDaddy** | ~1000 ₽/год | ✅ | ❌ | International, needs foreign card |

**Decision logic:** Prefer Reg.ru for new projects because:
1. API works with just username + alternative password (no separate appkey needed)
2. Андрей already has a Reg.ru account set up
3. Account email is dedicated to this purpose
4. Only downside: IP must be whitelisted in dashboard

## Reg.ru API Quick Reference

### IMPORTANT: Authentication Mechanism

Reg.ru API v2 does NOT use a separate "API key" token. Instead:

1. **Alternative password** — set in Reg.ru Personal Account → Настройки API → Альтернативный пароль. This is what you use as the `password` field in API calls (not your main account password, though they can be the same).
2. **IP whitelist** — after setting up the alternative password, you MUST add the server's IP address to the allowed range: Настройки API → Диапазоны IP-адресов → Добавить IP. Without this, API returns `ACCESS_DENIED_FROM_IP`.

### API Endpoint and Request Format

Base URL: `https://api.reg.ru/api/regru2/`

The API uses **form-encoded POST data** (not JSON body). Use `-d` parameters:

```bash
curl -s -X POST 'https://api.reg.ru/api/regru2/nop' \
  -d 'username=magilanss80@gmail.com' \
  -d 'password=ALTERNATIVE_PASSWORD' \
  -d 'output_content_type=plain' \
  -d 'show_input_params=1'
```

If you send JSON body instead of form-encoded data, you get `NO_AUTH` (No authorization mechanism selected).

### Available Functions (key ones)

| Function | Endpoint | Purpose |
|----------|----------|---------|
| Test connection | POST `/api/regru2/nop` | Verify auth works |
| Balance check | POST `/api/regru2/user/get_balance` | Check available funds |
| Domain check | POST `/api/regru2/domain/check` | Check if domain is available |
| Domain register | POST `/api/regru2/domain/create` | Register a new domain |
| DNS records | POST `/api/regru2/zone/add_alias` | Add A record (subdomain → IP) |
| DNS records list | POST `/api/regru2/zone/get_resource_records` | List all DNS records |
| DNS record remove | POST `/api/regru2/zone/remove_record` | Delete a DNS record |

See the full API catalog at: `https://www.reg.ru/reseller/api2doc`

### Balance Check Example

```bash
curl -s -X POST 'https://api.reg.ru/api/regru2/user/get_balance' \
  -d 'username=magilanss80@gmail.com' \
  -d 'password=ALTERNATIVE_PASSWORD' \
  -d 'output_content_type=json'
```

### Get Prices for Specific TLDs (regular account)

```bash
curl -s -X POST 'https://api.reg.ru/api/regru2/domain/get_prices' \
  -d 'username=magilanss80@gmail.com' \
  -d 'password=MAIN_OR_ALT_PASSWORD' \
  -d 'output_content_type=json' \
  -d 'input_format=json' \
  -d 'input_data={"domains":[{"dname":"domain-to-check.info"},{"dname":"domain-to-check.com"}]}'
```

Returns all TLDs with their registration prices. Pipe through jq to find specific TLDs.

### Domain Check (⚠️ Reseller Only)

⚠️ **NOTE:** `domain/check` is available ONLY to reseller accounts. Regular accounts get `RESELLER_AUTH_FAILED`. To check availability for a regular account, try registering directly — API returns an error if taken.

### Domain Register Example

```bash
curl -s -X POST 'https://api.reg.ru/api/regru2/domain/create' \
  -d 'username=magilanss80@gmail.com' \
  -d 'password=ALTERNATIVE_PASSWORD' \
  -d 'output_content_type=json' \
  -d 'domain_name=andreystairs.info' \
  -d 'period=1' \
  -d 'person_id=1'
```

Note: `person_id=1` is the default administrator persona for new accounts. The user must have funds in their Reg.ru balance to complete registration.

### Finding the Config in Reg.ru Dashboard

1. Login at reg.ru → click email (top-right) → "Настройки"
2. Or directly: after login, click the hamburger menu → "Настройки" → "API"
3. **Section 1: Альтернативный пароль** — click "Настроить", set a password used for API calls
4. **Section 2: Диапазоны IP-адресов** — must add the calling server's IP (e.g. 91.132.57.16) otherwise `ACCESS_DENIED_FROM_IP`
5. **Section 3: Аутентификация по SSL** — optional, for production use

### Reseller vs Regular Account Limitations

Reg.ru API v2 has **two tiers**:

**Regular (non-reseller) account** — what Андрей has:
- ✅ `nop` — test connection
- ✅ `user/get_balance` — check funds
- ✅ `domain/get_prices` — list all TLD prices
- ✅ `domain/create` — register a domain
- ✅ `zone/add_alias` — add DNS records
- ❌ `domain/check` — RESELLER_AUTH_FAILED (reseller only)
- ❌ `domain/get_suggest` — RESELLER_AUTH_FAILED (reseller only)

Since `domain/check` is unavailable, use one of these to verify availability:
- **Option A**: Call `domain/create` directly — if domain is taken, API returns a clear error
- **Option B**: Use the whois service at `https://www.reg.ru/whois/` (web UI)
- **Option C**: Try registering — if occupied, the API tells you

### Auth Debugging

| Error | Cause | Fix |
|-------|-------|-----|
| `NO_AUTH` | Wrong request format (JSON body instead of form-encoded) | Use `-d` params, not JSON body |
| `ACCESS_DENIED_FROM_IP` | Server IP not whitelisted | Add IP in Настройки API → Диапазоны IP-адресов |
| `PASSWORD_AUTH_FAILED` | Wrong password | Check alternative password was set correctly |
| `RESELLER_AUTH_FAILED` | Function only available to resellers | Use a different function (see tier table above) |
| `undef` error | Wrong endpoint URL or method | Use `POST /api/regru2/FUNCTION_NAME` |

## Account Data

Store in Vault:
- `regru_account` — email, login, password
---

## Workflow: New Project Setup

1. User chooses/registers at a registrar (Reg.ru for this project)
2. User creates an account and API key (or alternative password)
3. User shares credentials with the agent
4. Agent checks domain availability
5. Agent registers the domain via API (200-1200 ₽/year)
6. Agent configures DNS A-record → points to server IP (91.132.57.16)
7. **Agent SSHs into the root server** to configure Caddy (see Server SSH Access below)
8. Agent configures Caddy on the server to serve content for the domain
9. Agent adds subdomains as needed (free): `cabinet.project.com`, `stairs.project.com`, etc.
10. SSL certificate is handled by Caddy automatically (Let's Encrypt)

## Server SSH Access (Root)

This server (91.132.57.16) — use `sshpass` (installed in container):

```bash
sshpass -p 'PASSWORD' ssh -o StrictHostKeyChecking=no root@91.132.57.16 'command'
```

### Important SSH Points
- Password: `@ceTenn1s` (confirm before use — may change)
- Host: 91.132.57.16, user: root
- Caddy config: `/etc/caddy/Caddyfile`
- After editing Caddyfile: `caddy reload --config /etc/caddy/Caddyfile`
- sshpass is installed: `which sshpass` → `/usr/bin/sshpass`

### Script
A reusable script is available at `scripts/ssh-root.sh` in this skill — it wraps sshpass with common operations.

## Caddy Configuration (Server-side)

On the root server, after SSH access, edit `/etc/caddy/Caddyfile`. Caddy handles Let's Encrypt SSL automatically.

### Default config pattern
The server's Caddyfile starts with global options, then per-domain blocks:

```caddyfile
{
    email your-email@example.com
    http_port 80
    https_port 443
}

# Catch-all for nip.io domains (testing)
*.91.132.57.16.nip.io {
    tls internal
    respond "Service not yet configured"
}

# Static site
domain.com {
    root * /var/www/domain
    file_server
}

# Proxy to internal Docker container
app.domain.com {
    reverse_proxy localhost:8081
}
```

### Key commands
```bash
# Validate config
caddy validate --config /etc/caddy/Caddyfile

# Reload after changes
caddy reload --config /etc/caddy/Caddyfile
# or
systemctl reload caddy
```

### Port switching
If Caddy is stuck on port 8080 (testing mode), switch to 80/443:
```bash
sed -i 's/http_port 8080/http_port 80/' /etc/caddy/Caddyfile
sed -i 's/https_port 8080/https_port 443/' /etc/caddy/Caddyfile
caddy reload --config /etc/caddy/Caddyfile
```

> 📖 For PHP+MySQL deployment via Docker, see [references/docker-php-mysql-deploy.md](references/docker-php-mysql-deploy.md)

## Pitfalls

- **Reg.ru API does NOT accept JSON body** — use form-encoded POST data (`curl -d 'key=val'`) even though the API docs show JSON examples. Sending a JSON body gives `NO_AUTH` ("No authorization mechanism selected").
- **For complex queries** (nested data like price checks), use `input_format=json` + `input_data=` with the data as a JSON string, keeping `username`/`password` as separate `-d` params. This works correctly for regular accounts.
- **Reg.ru requires IP whitelist** — after setting alternative password, you MUST add the server IP to Настройки API → Диапазоны IP-адресов. Otherwise `ACCESS_DENIED_FROM_IP`.
- **Reg.ru doesn't allow login until email is confirmed** — the user must click the confirmation link first. The welcome email has two CTAs: "Подтвердить email" and "Перейти в Личный кабинет".
- **Reg.ru API settings are NOT under "Security"** — they're in the main menu → Настройки → API (a dedicated section called "Настройки API"). Three sub-sections: Альтернативный пароль, Диапазоны IP-адресов, Аутентификация по SSL.
- **2domains is dead** — they transferred all accounts to Reg.ru effective Dec 1, 2024. Don't suggest 2domains.
- **Timeweb API requires a support ticket to get appkey** — not worth it for one-time domain operations. Use Reg.ru for domains.
- **.ru domains require Gosuslugi ID from Sept 2026** — avoid for new projects. Use .info, .com, or .su.
- **Subdomains are free** — any `*.domain.com` can be created via DNS A-record, no extra purchase needed.
- **SSL is free** via Let's Encrypt (Caddy auto-configures it) — never buy a paid SSL certificate
- **Domain transfer** if the user already has a domain registered elsewhere — use the new registrar's transfer service (Reg.ru has free transfer)
- **Web interface available via browser tool** — some operations (payment setup, promo codes, SSL ordering) need the web UI, not the API. See references/web-interface-access.md
- **Caddy (HTTPS on 80/443) and VPN (Xray/Reality) port conflict** — both want port 443. Reality is NOT HTTP traffic so it cannot be proxied through Caddy. Solution: use iptables DNAT to route VPN traffic through a different port:
  ```bash
  # VPN on a non-standard port via iptables DNAT
  iptables -t nat -A PREROUTING -p tcp --dport 1023 -j DNAT --to-destination LXC_IP:1023
  
  # Caddy stays on 80/443 for normal web traffic
  # No conflict because VPN uses port 1023, Caddy uses 443
  ```
  Note: This works because the provider blocks ports >1024 externally, but iptables DNAT on the host can still forward to internal containers.
- **Caddy: hostname matching** — `http://hermes.91.132.57.16.nip.io:8085` матчит ТОЛЬКО запросы с Host-заголовком `hermes.91...`. `curl localhost:8085` идёт с `Host: localhost:8085` → не матчит → 404. Для тестовых/внутренних сервисов использовать `http://:8085 { ... }` (матчит любой хост на порту).
- **Caddy: `handle_path` может давать Content-Length:0** — при комбинации `handle_path` + `reverse_proxy` в одном блоке Caddy может направлять запросы в `reverse_proxy` вместо `file_server`. Для чистой статики убрать `handle_path` и `reverse_proxy`, оставить только `root * /path; file_server`. Всегда проверять: `curl -s localhost:PORT/path/ | wc -c`.
- **Caddy: sed ломает форматирование** — вставка блоков через `sed` может поместить всё на одну строку (Caddy требует `}` на отдельной строке). После любой правки: `caddy fmt --overwrite /etc/caddy/Caddyfile && systemctl restart caddy`.
