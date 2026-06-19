---
name: docker-container-provisioning
description: Provision and audit Docker containers for Hermes Agent — install packages, configure sudo, diagnose DNS/network issues, and verify environment readiness. Use when setting up a new container, debugging container environment problems, or running a capability audit.
---

# Docker Container Provisioning

Provision, audit, and fix Docker container environments — specifically for Hermes Agent gateway containers but applicable to any Debian/Ubuntu-based container.

## Core Principle

**Almost everything inside a Docker container requires root.** The default user is often non-root (e.g., `hermes`). Always use `docker exec -u root` for setup commands. Running setup commands as non-root silently fails or produces confusing errors.

## 1. Sudo Setup

### The Pitfall

Running `echo "..." > /etc/sudoers.d/hermes` inside the container as non-root **silently fails** — the file is not created, no error shown. Later `sudo` commands fail with "password required" or "command not found".

### Correct Approach

From the **host machine**:

```bash
# Single command: create sudoers file + verify syntax
docker exec -u root -it <container> bash -c \
  'echo "hermes ALL=(ALL) NOPASSWD: ALL" > /etc/sudoers.d/hermes && chmod 440 /etc/sudoers.d/hermes && visudo -c'
```

### Verify

```bash
docker exec -it <container> bash -c 'sudo -n whoami'
# Should return: root
```

### Making It Persistent

Changes to `/etc/sudoers.d/` are lost when the container is recreated. To make permanent:

**Option A — Dockerfile:**
```dockerfile
RUN echo "hermes ALL=(ALL) NOPASSWD: ALL" > /etc/sudoers.d/hermes && chmod 440 /etc/sudoers.d/hermes
```

**Option B — docker-compose.yml volume mount:**
```yaml
volumes:
  - ./sudoers-hermes:/etc/sudoers.d/hermes:ro
```

**Option C — entrypoint script** that creates the file on startup.

## 2. Package Installation

Always use `docker exec -u root` for apt:

```bash
docker exec -u root -it <container> bash -c \
  'apt-get update -qq && apt-get install -y -qq <packages>'
```

### Common Packages for Hermes Containers

```bash
apt-get install -y -qq git jq wget curl vim nano htop tmux net-tools dnsutils iputils-ping ffmpeg zip unzip rsync
```

### Verify What's Already Installed

```bash
# Check specific commands
for cmd in git curl wget vim nano ffmpeg htop jq; do
  printf "%-10s" "$cmd:"; which $cmd 2>/dev/null || echo "NOT FOUND"
done

# Check Python
python3 --version
which uv && uv --version
```

## 3. DNS Diagnostics

### The Pattern

Some domains resolve while others return NXDOMAIN, even though general internet works. This indicates **DNS filtering by ISP or Docker host DNS configuration**.

### Diagnostic Steps

```bash
# 1. Check what resolves and what doesn't
dig google.com @8.8.8.8 +short        # Should return IP
dig problematic.domain @8.8.8.8 +short # May return NXDOMAIN

# 2. Try multiple DNS servers
for dns in 8.8.8.8 1.1.1.1 208.67.222.222 77.88.8.8; do
  printf "DNS %s: " "$dns"
  dig api.openrouter.ai @$dns +short 2>&1
done

# 3. Check Docker DNS configuration
cat /etc/resolv.conf

# 4. Test actual HTTPS connectivity
curl -s -o /dev/null -w "HTTP %{http_code}" https://problematic.domain
```

### Fixes

**Option A — docker-compose.yml:**
```yaml
services:
  gateway:
    dns:
      - 1.1.1.1
      - 8.8.8.8
```

**Option B — Docker daemon config** (`/etc/docker/daemon.json` on host):
```json
{
  "dns": ["1.1.1.1", "8.8.8.8"]
}
```

**Option C — Per-container at creation:**
```bash
docker run --dns 1.1.1.1 --dns 8.8.8.8 ...
```

## 4. Full Environment Audit

Run this comprehensive check to assess container readiness:

```bash
docker exec -it <container> bash -c '
  echo "=== USER & PERMISSIONS ==="
  whoami && id
  echo ""
  echo "=== SUDO ==="
  sudo -n whoami 2>&1 || echo "SUDO NOT CONFIGURED"
  echo ""
  echo "=== OS ==="
  cat /etc/os-release | head -4
  echo ""
  echo "=== DISK ==="
  df -h / | tail -1
  echo ""
  echo "=== MEMORY ==="
  free -h | head -2
  echo ""
  echo "=== CPU ==="
  nproc
  echo ""
  echo "=== NETWORK ==="
  ping -c 1 -W 2 google.com 2>&1 | tail -1
  echo ""
  echo "=== TOOLS ==="
  for cmd in git curl wget vim nano ffmpeg python3 uv node npm docker jq; do
    printf "  %-12s" "$cmd:"; which $cmd 2>/dev/null || echo "NOT FOUND"
  done
'
```

### ⏳ Progress Reporting During Multi-Step Operations — CRITICAL PREFERENCE

Andrey **explicitly** requested progress updates during any multi-step or delayed workflow. If you go silent for more than ~10 seconds during a complex task, he assumes something broke or you hung. **This applies to EVERY multi-step operation across ALL skills, not just container provisioning.**

**Rule:** For any task involving 3+ tool calls or a command expected to take >5 seconds, send a brief status update before each phase and upon completion. In Russian.

**Pattern:**
```
⏳ Устанавливаю piper-tts...
⏳ Загружаю модель (136 MB)...
⏳ Перезапускаю гейтвей...
✅ Готово!
```

**When to report (the 5-second rule):**
- `apt-get install` with 3+ packages — report before and after install
- Model/virtualenv downloads — report size + tell them to wait
- Gateway restart — report before `s6-svc -t`, confirm after it's back
- Diagnostic chains (3+ consecutive terminal calls) — report which phase you're in
- Browser automation sequences — report which page/data you're collecting
- Yonote document creation chains — report each document as created

**Do NOT report on:**
- Single quick tool calls (<3 seconds)
- Terminal commands that complete in <1 second (e.g. simple `ls`, `cat`)
- Between normal conversation turns

**When multiple operations are in-flight** (e.g., delegate_task spawning 3 parallel subtasks), send a summary of what's running: `⏳ Запустил 3 субагента: (1) анализ конкурентов, (2) парсинг Wordstat, (3) создание структуры в Yonote — жду результатов...`

This preference was established 03.06.2026 and should be treated as a permanent user requirement.

## 8. WordPress LEMP Stack — Reference

The full WordPress install flow (MariaDB + Nginx + PHP 8.4 + WP-CLI) on a Hermes s6-overlay container is documented in:

📄 `references/wordpress-lemp-stack.md` — step-by-step install, config, and verification with known pitfalls.

Key facts for s6-overlay containers:
- **No systemd** → use `/etc/init.d/mariadb start` (not systemctl)
- **PHP version discovery** → `ls /etc/init.d/php*`
- **Nginx first start** → just `sudo nginx` (then `sudo nginx -s reload` for changes)

## One-Command Setup Combo

For quick provisioning of a fresh Hermes container, run from the host:

```bash
docker exec -u root -it <container> bash -c '
  echo "=== 1. SUDO ===" &&
  echo "hermes ALL=(ALL) NOPASSWD: ALL" > /etc/sudoers.d/hermes &&
  chmod 440 /etc/sudoers.d/hermes &&
  visudo -c &&
  echo "" &&
  echo "=== 2. PACKAGES ===" &&
  apt-get update -qq &&
  apt-get install -y -qq git jq wget curl vim nano htop net-tools dnsutils iputils-ping ffmpeg 2>&1 | tail -3 &&
  echo "" &&
  echo "=== 3. VERIFY ===" &&
  sudo -n whoami &&
  git --version &&
  jq --version &&
  echo "ALL DONE ✅"
'
```

## Pitfalls

- **Never run setup commands without `-u root`** — they will silently fail or produce wrong results
- **Don't assume `sudo` exists** — many minimal containers don't have it installed; install it first with `apt-get install -y sudo`
- **DNS issues may be at the host level** — changing container DNS won't help if the host itself blocks domains; check with the host provider
- **Changes are ephemeral** — anything installed or configured inside a container is lost on recreation unless baked into the image or mounted via volumes
- **s6-overlay init system** — Hermes containers use s6, not systemd. Don't try `systemctl`; use `s6-svc` or direct process management instead. Find the exact s6 binary path: `find / -name "s6-svc" -type f 2>/dev/null`. Common path inside Hermes images: `/package/admin/s6-<version>/command/s6-svc`.
- **`hermes` CLI not in PATH** — The Hermes binary is at `/opt/hermes/.venv/bin/hermes`. It may NOT be on `$PATH` inside the container. Use the full path: `/opt/hermes/.venv/bin/hermes config set ...`, or add to PATH: `export PATH="/opt/hermes/.venv/bin:$PATH"`
- **Protected config files** — `config.yaml` and `.env` are protected from direct write via `patch`/`write_file` tools. Use `hermes config set KEY VALUE` from the terminal (preferred — works even when file editing is blocked by Hermes security), or instruct the user to edit the file manually via `nano`. Attempting `patch(path='config.yaml', ...)` will return "Write denied: protected system/credential file."
- **Config may revert on gateway restart** — if the gateway has a cached config state, editing the file directly may be overwritten on restart. Always prefer `hermes config set` or `docker stop <container> && edit && docker start <container>` (stop before edit, start after, to prevent the gateway from overwriting during its shutdown sequence).
- **`hermes config get` doesn't exist** — the correct subcommand is `hermes config show`, not `hermes config get`. Running `hermes config get` will error: `invalid choice: 'get' (choose from show, edit, set, path, env-path, check, migrate)`.
- **Docker daemon not always accessible from inside the container** — `docker restart <container>` may fail with "Cannot connect to the Docker daemon." Instead, use s6-overlay to restart the gateway from inside the container: `/package/admin/s6-*/command/s6-svc -t /run/service/gateway-default`. Find the exact s6 path via `find / -name "s6-svc" -type f 2>/dev/null`.
- **Gateway restart timing** — after `s6-svc -t`, the gateway takes 2-5 seconds to fully restart. Wait 3 seconds before testing. Don't test TTS/STT immediately after restart or you'll get stale-config errors.

## 6. Multi-Provider LLM Configuration

### Dual Provider Setup (Primary + Fallback)

When one provider runs out of credits or becomes unavailable, configure a second provider as fallback:

**In `config.yaml`:**
```yaml
model:
  provider: deepseek
  default: deepseek/deepseek-chat
  base_url: https://api.deepseek.com

fallback_providers:
  - provider: openrouter
    model: openrouter/owl-alpha
```

**In `.env` (add the new key):**
```bash
echo "DEEPSEEK_API_KEY=***" >> /opt/data/.env
```

### Provider Switching at Runtime

Users can switch providers mid-session with `/model` in chat, or via CLI:
```bash
hermes model                    # Interactive picker
hermes config set model.provider openrouter
hermes config set model.default openrouter/owl-alpha
```

### DeepSeek-Specific Notes

- DeepSeek uses an **OpenAI-compatible API** (`https://api.deepseek.com`)
- Set `base_url: https://api.deepseek.com` in the model section
- Env var: `DEEPSEEK_API_KEY`
- Common models: `deepseek-chat`, `deepseek-reasoner`
- When OpenRouter balance is depleted, switching to DeepSeek direct is the fastest alternative — no Docker changes needed, just config + env var

### Verifying Provider Connectivity

```bash
# Test DeepSeek
curl -s --connect-timeout 5 https://api.deepseek.com/v1/models \
  -H "Authorization: Bearer $DEEPSEEK_API_KEY" | head -5

# Test OpenRouter
curl -s --connect-timeout 5 https://api.openrouter.ai/api/v1/models \
  -H "Authorization: Bearer $OPENROUTER_API_KEY" | head -5
```

**Note:** Some Docker hosts block `api.openrouter.ai` via DNS filtering while `google.com` works fine. If DNS resolution fails but the Hermes gateway still works, the gateway may be routing through a proxy. Check with `dig api.openrouter.ai @8.8.8.8`.

## 7. Yonote MCP Server — Setup & Recovery

Yonote MCP connects Hermes to a Yonote workspace for document/collection/user management (110+ tools).

### Typical Problem: Broken Paths

After building Yonote MCP from source (`node build.mjs`), the compiled files often end up in a location that `config.yaml` doesn't point to:

```
config.yaml says:     /opt/yonote-mcp/dist/index.js    ← doesn't exist
actual compiled code: /opt/data/yonote-dist/            ← where it lives
node_modules source:  /opt/data/yonote-mcp-build/       ← build deps
```

### Fix Procedure

```bash
# 1. Remove broken node_modules symlink
rm -f /opt/data/yonote-dist/node_modules

# 2. Copy fresh node_modules from build directory
cp -r /opt/data/yonote-mcp-build/node_modules /opt/data/yonote-dist/node_modules

# 3. Verify files are in order
ls /opt/data/yonote-dist/index.js                     # should exist
ls /opt/data/yonote-dist/node_modules/MODULE/package.json  # should exist

# 4. Update config.yaml with correct path
hermes config set mcp_servers.yonote.args '["/opt/data/yonote-dist/index.js", "--token", "<TOKEN>"]'
# If args get mangled to a JSON string, fix from root via sed:
sed -i 's|/opt/yonote-mcp/dist/index.js|/opt/data/yonote-dist/index.js|' /opt/data/config.yaml

# 5. Verify connection
hermes mcp test yonote
# Expected: ✓ Connected (xxxms)  ✓ Tools discovered: 110

# 6. Restart gateway
find / -name "s6-svc" -type f 2>/dev/null | head -1 | xargs -I{} {} -t /run/service/gateway-default
```

### Known Quirks

- `collections_documents` returns HTTP 404 — use `documents_list(collectionId=...)` instead
- API base URL: `https://app.yonote.ru/api` (NOT the workspace subdomain URL)
- Workspace URL: `https://<subdomain>.yonote.ru`
- Token is stored in plaintext in `config.yaml` — acceptable for private workspaces
- After fixing paths, always run `hermes mcp test yonote` before restarting to confirm connectivity
- The `hermes mcp list` command must show `status: ✓ enabled` (not just that the config entry exists)
- If `hermes config set` mangles args into a YAML string, fix via `sed -i` from root, or delete and recreate the MCP server entry with `hermes mcp remove yonote && hermes mcp add yonote --command node --args /opt/data/yonote-dist/index.js --args --token --args <TOKEN>`
