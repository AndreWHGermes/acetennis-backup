---
name: infrastructure-reconnaissance
description: Systematically audit a Linux server's infrastructure from an agent container — Docker Swarm + Compose containers, reverse proxies (Caddy/Traefik/nginx), DNS, databases, port conflicts, and compose files. Produces a phased report with tiered issue classification and a recovery plan.
version: 1.0.0
author: Hermes Agent
license: MIT
platforms: [linux]
tags: [reconnaissance, audit, docker, swarm, caddy, traefik, devops, recovery-planning]
---

# Infrastructure Reconnaissance

## When to use

Use this when:
- A user asks "проверь всю систему", "что работает, что нет", "составь план восстановления"
- You're about to make changes and need a baseline inventory first
- The system has multiple Docker Compose projects + Swarm stacks + reverse proxy + multiple databases
- There are unexplained 404s, timeouts, or "service not found" errors
- The user reports "система не работает" without specifics
- A user asks about **upgrading or replacing the server** — see `references/capacity-planning-and-procurement.md` for the full capacity planning + price comparison workflow

Do NOT use when:
- The task is a simple single-container check
- The audit is specifically about multi-agent AI system spec verification (use `system-audit` instead)
- The user only needs to check a single service's health

## Phase 0: Registry — supplementary truth (before Docker is available)

When Docker is down or containers have crashed, use **port registries** as the best surviving source of what was deployed and on what ports.

**Check for a port registry file:**
```bash
cat /opt/data/registry/ports.md 2>/dev/null || cat ~/registry/ports.md 2>/dev/null
```

**What to extract from port registry:**
- Every domain → port mapping (e.g. `app.spbstairs.info → port 8760`)
- Alternative service names (e.g. `crm-old.spbstairs.info → port 8081`)
- Whether the service ran in Docker or as a host process (e.g. `Docker контейнер` vs `localhost`)
- Stack labels: `CRUD`, `DASHBOARD`, `SITE`, `CMS`, `DB`

**Cross-reference registry with reality:**
| Declared in registry | Found on port | Status |
|---|---|---|
| app.spbstairs.info :8760 | Nothing listening | ❌ dead container |
| bormostats.example :8101 | Service responding | ✅ alive |
| mock.spbstairs.info :8762 | Nothing | ❌ dead |

**Important:** The registry may be stale — treat it as the *design intent*, not current state. Flag discrepancies between registry and reality as findings.

Use the registry to produce a **must-rebuild list** — containers declared in registry that no longer exist after a crash.

## Phased reconnaissance methodology

Work through these phases in order. Each phase depends on the previous one.

### Phase 1: Docker inventory

First establish what containers exist and whether they're alive. Access the Docker host via SSH if the agent runs inside a container.

**Step 1.1: SSH access to host**
```bash
ssh -i <key> -o StrictHostKeyChecking=no root@<host_ip>
```

**Step 1.2: All containers (Swarm + standalone)**
```bash
docker ps -a --format 'table {{.Names}}\t{{.Status}}\t{{.Ports}}\t{{.Image}}'
```

**Step 1.3: Swarm stacks**
```bash
docker stack ls
docker service ls
```

For each stack, get per-service status:
```bash
docker stack ps <stack_name> --no-trunc | head -30
```

**Step 1.4: Standalone Docker Compose projects**
```bash
find /root -maxdepth 3 -name 'docker-compose*' -o -name 'compose*' 2>/dev/null
find /opt -maxdepth 4 -name 'docker-compose*' -o -name 'compose*' 2>/dev/null
```

**Step 1.5: Swarm stacks vs compose — note the difference**
- `docker stack ls` shows Swarm stacks (deployed from compose with `docker stack deploy`)
- `docker-compose ls` shows Compose projects (v2 plugin)
- Stacks and compose can coexist — don't assume one excludes the other

### Phase 2: Network topology

Map all Docker networks and understand connectivity.

```bash
docker network ls
```

For each overlay/bridge network:
```bash
docker network inspect <network_name> --format '{{range .Containers}}{{.Name}} {{.IPv4Address}}{{"\n"}}{{end}}'
```

Key questions:
- Are Swarm services on overlay networks (10.0.x.x) or bridge (172.17.x.x)?
- Can standalone containers reach Swarm services and vice versa?
- Are ingress ports conflicting with host processes?

### Phase 3: Reverse proxy analysis

This is the most important phase — the reverse proxy is the public face of all services.

**Step 3.1: Identify the reverse proxy**
Check what's listening on ports 80 and 443:
```bash
ss -tlnp | grep -E ':80 |:443 '
```

Common candidates: Caddy (process name `caddy`), nginx, Traefik, haproxy.

**Step 3.2: Read the proxy config**
```bash
# Caddy
cat /etc/caddy/Caddyfile

# nginx
cat /etc/nginx/sites-enabled/*

# Traefik
# config is often in Swarm service labels or a mounted traefik.yml
```

**Step 3.3: Map every domain to its upstream**
Extract from the config file:
```
domain.tld → <upstream_ip>:<port>   ⚠️ verify with Phase 1 & 2
```

**Step 3.4: Detect dead routes**
Cross-reference every upstream IP:port in the proxy config against actual running containers from Phase 1.
- Mark upstreams that point to non-existent IPs
- Mark upstreams that point to containers on the wrong port
- Mark upstreams to ports that no container exposes

**Step 3.5: Check compression/bandwidth optimisation** (when the user asks about traffic savings)
Check nginx gzip/Brotli settings — this is a common silent bandwidth drain:
```bash
grep -r -i 'gzip\|brotli' /etc/nginx/ 2>/dev/null | head -30
nginx -V 2>&1 | grep -i brotli
```

**Key finding:** if `gzip_types` is commented out, only `text/html` is compressed — CSS, JS, JSON, SVG pass uncompressed. See `references/nginx-compression-tuning.md` for diagnosis, recommended config, and apply steps.

**Step 3.6: Detect port conflicts**
Check if proxy-claimed ports (80/443) are shared with another proxy or Docker ingress:
```bash
ss -tlnp | grep -E ':80 |:443 |:8000 '
```
If two processes claim the same host port → port conflict.

### Phase 4: DNS verification

Check every configured domain:
```bash
for d in domain1.ru sub.domain1.ru domain2.info; do
  echo "$d: $(dig +short $d 2>/dev/null || host $d 2>/dev/null)"
done
```

Cross-reference DNS resolution against the server's actual IP. Note domains that:
- Resolve to a different server (not this one)
- Don't resolve at all
- Have both A and AAAA records (dual-stack)

### Phase 5: Database health

**Step 5.1: Find all database containers**
From Phase 1, identify PostgreSQL, MySQL, MariaDB, Redis containers.

**Step 5.2: PostgreSQL**
```bash
docker exec <pg_container> pg_isready -U postgres
docker exec <pg_container> psql -U postgres -c '\l'
docker exec <pg_container> psql -U postgres -d <db_name> -c '\dt'
```

**Step 5.3: MySQL/MariaDB**
```bash
docker exec <mysql_container> mysql -u root -p<PASSWORD> -e 'SHOW DATABASES;'
docker exec <mysql_container> mysql -u root -p<PASSWORD> -D <db_name> -e 'SHOW TABLES;'
```

**Step 5.4: Redis**
```bash
docker exec <redis_container> redis-cli ping  # expects PONG
```

### Phase 6: Compose file analysis

Read every compose file found in Phase 1.4. For each file, extract:
- Services declared
- Port mappings (host:container)
- Environment variables (secrets redacted)
- Volume mounts
- Network attachments
- Traefik/Caddy labels
- Depends_on relationships

Then compare declared services against running containers from Phase 1:
| Declared in compose | Running in Docker | Δ |
|---|---|---|
| service X on port 8080 | Running on port 8081 | ⚠️ different port |
| service Y | Not found | ❌ missing |
| Postgres with healthcheck | Healthy | ✅ |

### Phase 7: Issue classification

Produce a tiered classification of all issues found:

| Tier | Label | Criteria | Action |
|------|-------|----------|--------|
| 🔴 P1 | **БЛОКЕР** | Site/service completely unreachable, data at risk, no workaround | Fix before anything else |
| 🟠 P2 | **КРИТИЧНО** | System partially available, degraded performance, single point of failure | Fix within 24h |
| 🟡 P3 | **ВАЖНО** | Functionality impaired, manual workaround exists | Plan within sprint |
| 🟢 P4 | **УЛУЧШЕНИЕ** | Missing monitoring, stale config, technical debt | Schedule when convenient |
| ⚪ P5 | **ВОПРОС** | Needs user decision before action can be taken | Ask user |

Example:
```markdown
| # | Проблема | Влияние | Тип |
|---|----------|---------|-----|
| P1 | Caddy не маршрутизирует домен X | Сайт недоступен | БЛОКЕР |
| P2 | Traefik конфликтует с Caddy за порт 80 | Нестабильность | КРИТИЧНО |
| P3 | Нет SSL-сертификатов | Браузеры ругаются | ВАЖНО |
```

### Phase 8: Architectural decision

After the audit, identify forced architectural decisions and present them to the user with options:

Example:
```
**Обнаружена проблема:** Два reverse proxy (Caddy + Traefik) конфликтуют за порты 80/443.

**Варианты решения:**
(a) Оставить Caddy, удалить Traefik (рекомендуется — Caddy стабилен, прост в конфигурации)
(b) Оставить Traefik, удалить Caddy (нужно обновить Traefik до v3)
(c) Оба, но на разных портах (Caddy 80/443 → Traefik 8080/8443)
```

### Phase 9: Recovery plan

Build a structured plan with phases in dependency order:

```markdown
## Пошаговый план (N этапов)

### 🔴 Этап N: Recovery plan structure

| Шаг | Действие | Команда/Детали | Время |
|-----|----------|----------------|-------|
| N.1 | Backup configs | `tar czf ...` | 2 мин |
| N.2 | Fix critical issue | ... | 15 мин |
| N.3 | Verify | ... | 2 мин |

### 🟠 Этап N+1: Next priority
...
```

Include for each step:
- Exact command
- Expected outcome
- Rollback instruction if applicable

Also include:
- **Uncertainties** — questions the user must answer before proceeding
- **Risks** — what can go wrong and how to mitigate
- **Time estimates** — per phase and total

## Pitfalls

| Pitfall | Workaround |
|---------|------------|
| **Docker socket not accessible from container** | SSH to the host (if key is set up) or use `docker -H tcp://host:2375` if exposed |
| **Traefik documented but Caddy running** | Trust running config, not stale docs. Flag discrepancy for user. |
| **Swarm services have no bridge IP** | They're on overlay networks — use overlay IP (10.0.x.x), not bridge IP |
| **Caddyfile has IPs that don't exist** | Cross-reference every upstream IP with docker inspect output. Flag dead routes. |
| **Swarm ingress network binds host ports** | `docker service inspect` shows PublishedPort — these may conflict with host processes |
| **Compose file declares secrets but they don't exist** | Check volume mounts and `.env` files — missing secrets cause silent failures |
| **Old Traefik v2.x with Docker Engine 29+** | Docker API version mismatch (v1.24 vs needed 1.40+) — upgrade Traefik or migrate away |
| **Traefik at 100%+ CPU, too many open files** | Traefik exhausted its file descriptor limit, common on v2.x with icecast / long-lived streaming connections (port 8000). Check `docker logs traefik_container 2>&1 | grep 'too many open files'`. Fix: `docker service update traefik_service --force` and increase ulimit. Icecast entryPoint is a common culprit — if unused, remove it. |
| **`ss` command not found in container** | Use `/proc/net/tcp` fallback: `cat /proc/net/tcp | awk 'NR>1 && $4 ~ /0A$/' | while read line; do local=$(echo \"$line\" | awk '{print $2}'); port=$(printf \"%d\" \"0x${local##*:}\"); echo \"LISTEN:$port\"; done`. State `0A` = LISTEN. Also try `netstat -tlnp` if available. |
| **Container code loss — session recovery from backups** | When a Docker container crashes and the code is lost, the only surviving evidence is in (a) port registry, (b) DNS records, (c) session history. If the session DB was also lost in the same crash, check `/opt/data/backups/state.db.*` backups — they may contain old sessions with context about what was deployed. See `references/session-recovery-from-state-backups.md` for SQLite query patterns. |
| **Port verification without `ss` on host via SSH** | `ssh root@host \"cat /proc/net/tcp\"` and parse locally, or `ssh root@host \"python3 -c \\\"...\\\"\"` for structured output. |
| **CPU shows 100% but real usage is low** | Dashboard may calculate CPU via `load_average / cores * 100` which is WRONG — load average includes I/O wait, not just CPU. Real CPU usage: read `/proc/stat` twice with 0.5s interval, compute `100 - (idle_delta / total_delta * 100)`. Or use `vmstat 1 2`. Load average is useful for queue detection but NEVER use it as CPU% on a dashboard. |
| **`docker update --memory` fails with \"Memory limit should be smaller than already set memoryswap limit\"** | Container started without `--memory-swap` → Docker sets MemorySwap=0 internally, but `docker update` checks that new memory ≤ existing swap. **Fix**: always set both: `docker update --memory="6G" --memory-swap="6G" <container>`. Use equal values to disable swap extension. Check: `docker inspect <container> --format '{{.HostConfig.Memory}} {{.HostConfig.MemorySwap}}'`. |
| **systemd-udevd eating CPU (12% + N clones at 3-5% each)** | **Symptom**: `ps aux --sort=-%cpu` shows many `systemd-udevd` processes with non-trivial CPU each. **Cause**: kernel flooding udev with device events — often a bad disk, USB loop, or stuck kernel module. **Diagnose**: `udevadm monitor` on the host (watch for rapid add/remove events) + `journalctl -u systemd-udevd --since '5 min ago'`. **Quick fix**: `systemctl restart systemd-udevd` (resets the daemon, may break the loop). **Permanent fix**: identify the noisy device (often a block device or DRM) and blacklist the kernel module or fix the udev rule. See `references/systemd-udevd-high-cpu.md`. |
| **Multiple compose files for the same project** | Run `docker-compose config` to see merged output |
| **PostgreSQL container up but no databases created** | Check if init scripts ran; some images create DB from env vars, some don't |
| **Subagent price research hangs or times out** | Browser-based subagents struggle with SPA sites (React/Vue) where prices load via JS. Fall back to direct Python scraping — see `references/capacity-planning-and-procurement.md` Phase 4 for the proven JSON-LD extraction methodology. |
| **Process claims port but curl returns 404** | The process is listening but has no route/handler for `GET /` |
| **Process listens on port 80/443, nc connects, but curl hangs with zero data received** | The port is hijacked by Docker's nftables/iptables DNAT rules — traffic reaches a container before the host process. Check: `nft list ruleset \| grep 'tcp dport 80'` or `iptables -t nat -L PREROUTING -n`. Look for `dnat to 172.x.x.x:80` lines. Docker Swarm services (especially old Traefik) create these rules via docker-proxy even when `docker ps` shows no port mapping. Fix: `docker service rm <old_swarm_service>` to remove the DNAT rule. For standalone containers, check `docker ps --format '{{.Names}} {{.Ports}}'` for any `0.0.0.0:80->` mapping and remove/stop that container.