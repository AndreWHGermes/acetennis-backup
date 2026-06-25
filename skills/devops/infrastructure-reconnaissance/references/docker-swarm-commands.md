# Docker Swarm + Caddy Infrastructure Reconnaissance Commands

> Compiled from a real session on acetennis.ru (Docker Engine 29.5.1, Docker Swarm, Caddy, Traefik v2.4)

## SSH from container to host

```bash
ssh -i /opt/data/home/.ssh/id_ed25519 -o StrictHostKeyChecking=no root@172.17.0.1
```

## Phase 1: Docker Inventory

### Swarm stacks
```bash
docker stack ls
# NAME                 SERVICES
# acetennis-app        1
# acetennis-backend    2
# acetennis-frontend   1
# acetennis-hasura     2
# acetennis_backend    2
# traefik              1
```

### Services in a stack
```bash
docker stack ps <stack_name> --no-trunc
docker service ls --filter name=<stack_name>
```

### All containers (Swarm + standalone)
```bash
docker ps -a --format 'table {{.Names}}\t{{.Status}}\t{{.Ports}}\t{{.Image}}'
```

### Container IP addresses (bridge network — standalone containers)
```bash
for c in hermes stairs-frontend stairs-php stairs-mysql; do
  echo -n "$c: "
  docker inspect "$c" --format '{{range .NetworkSettings.Networks}}{{.IPAddress}} {{end}}'
done
```

### Container IP addresses (overlay network — Swarm containers)
```bash
docker inspect <swarm_container_id> --format '{{range .NetworkSettings.Networks}}{{.IPAddress}} {{end}}'
# Returns overlay IP like: "10.0.0.139 10.0.2.165"
# First is ingress, second is custom overlay
```

### Find compose files across the filesystem
```bash
find /root -maxdepth 3 -name 'docker-compose*' -o -name 'compose*' 2>/dev/null
find /opt -maxdepth 4 -name 'docker-compose*' -o -name 'compose*' 2>/dev/null
find /home -maxdepth 4 -name 'docker-compose*' -o -name 'compose*' 2>/dev/null
```

## Phase 2: Network topology

### List all networks
```bash
docker network ls
# NETWORK ID     NAME                        DRIVER    SCOPE
# uqcdsjtyy6nm   acetennis_backend_default   overlay   swarm
# 3353fbdce992   bridge                      bridge    local
# 4bfea527c305   docker_gwbridge             bridge    local
# 1xxap4zf8wxa   ingress                     overlay   swarm
# 6b0ba8ec0c9a   stairs-docker_stairs_net    bridge    local
# cy21furibmy5   swarm-network               overlay   swarm
```

### Inspect network members
```bash
docker network inspect <network_id> --format '{{range .Containers}}{{.Name}} {{.IPv4Address}}{{"\n"}}{{end}}'
```

### Swarm overlay network — key detail
- Swarm services on overlay networks get 10.0.x.x IPs
- Standalone containers on bridge network get 172.17.x.x IPs
- These networks are ISOLATED from each other unless connected to both

## Phase 3: Reverse proxy

### Identify what's on ports 80/443
```bash
ss -tlnp | grep -E ':80 |:443 |:8000 '
# COMMAND   PID  USER   FD   TYPE DEVICE    NODE NAME
# caddy    770  caddy  12u  IPv6  37703     0t0  TCP *:http (LISTEN)
# caddy    770  caddy   7u   IPv6  37705    0t0  TCP *:https (LISTEN)
# dockerd  866  root   100u  IPv6  39088    0t0  TCP *:8000 (LISTEN)
```

### Read Caddyfile
```bash
cat /etc/caddy/Caddyfile
```

### Read all Caddy upstreams
```bash
grep -E 'reverse_proxy|root \*' /etc/caddy/Caddyfile
```

### Check Traefik Docker API version issue
```bash
docker service logs traefik_traefik --tail 10 2>&1 | grep -i error
# Common error: "client version 1.24 is too old. Minimum supported API version is 1.40"
# This means the Traefik container's Docker client is too old for the Docker Engine
```

### Traefik port binding check
```bash
docker service inspect traefik_traefik --format '{{json .Endpoint.Ports}}'
# [{"Protocol":"tcp","TargetPort":80,"PublishedPort":80,"PublishMode":"ingress"},...]
```

### Fix missing Traefik ACME file
```bash
mkdir -p /root/traefik/acme
touch /root/traefik/acme/acme.json
chmod 600 /root/traefik/acme/acme.json
docker service update --force traefik_traefik
```

## Phase 4: DNS verification

### Check domain resolution
```bash
for d in domain1.ru sub.domain1.ru domain2.info; do
  echo "--- $d ---"
  host "$d" 2>/dev/null || dig +short "$d" 2>/dev/null || echo 'NOT RESOLVING'
done
```

### Check via HTTP with explicit Host header
```bash
curl -s -o /dev/null -w '%{http_code}' --resolve domain.ru:80:127.0.0.1 http://domain.ru/
```

## Phase 5: Database health

### PostgreSQL
```bash
docker exec <pg_container> pg_isready -U postgres
docker exec <pg_container> psql -U postgres -c '\l'
docker exec <pg_container> psql -U postgres -d <db_name> -c '\dt'
```

### MySQL
```bash
docker exec <mysql_container> mysql -u root -p<PASSWORD> -e 'SHOW DATABASES;'
docker exec <mysql_container> mysql -u root -p<PASSWORD> -D <db_name> -e 'SHOW TABLES;'
```

### Redis
```bash
docker exec <redis_container> redis-cli ping
# Expected: PONG
```

## Phase 6: Port conflict detection

### List ALL listening ports
```bash
ss -tlnp | grep -v '127.0.0.1'
# Shows ports open to the world
```

### Check a specific port owner
```bash
lsof -i :80 2>/dev/null | head -5
# COMMAND  PID  USER   FD   TYPE DEVICE NODE NAME
# caddy   770  caddy   12u  IPv6 37703  0t0  TCP *:http (LISTEN)
```

### Check Docker ingress port binding
```bash
docker service ls
# Look at PORTS column for PublishedPort
```

## Phase 7: Service health checks

### Test backend connectivity
```bash
# From inside a container
docker exec <container_id> wget -q -O- http://localhost:80/ --timeout=5 2>&1 | head -5
# Or use curl if available
docker exec <container_id> curl -s -o /dev/null -w '%{http_code}' http://localhost:80/
```

### Fallback: direct IP health check
```bash
for ip in 172.17.0.2 172.17.0.3 172.17.0.4; do
  echo -n "$ip: "
  curl -s -o /dev/null -w '%{http_code}' --connect-timeout 3 "http://$ip/"
  echo
done
```

### Check Swarm service inside overlay
```bash
# Exec into a Swarm container, then curl the service name (DNS inside overlay)
docker exec <swarm_container> sh -c 'wget -q -O- http://<service_name>:<port>/' 2>&1 | head -5
```

## Phase 8: Filesystem / volume checks

### Check if nginx containers have content
```bash
docker exec <nginx_container> ls /usr/share/nginx/html/
# Empty = frontend not deployed
```

### Check app source directory
```bash
docker exec <app_container> ls /app/ 2>/dev/null | head -20
```

## Phase 9: Resource usage

```bash
df -h
free -h
docker system df 2>/dev/null
```

## Delta table output format

After reconnaissance, produce a comparison:

```markdown
| Domain/Service | Expected (from Caddy/compose) | Actual | Δ |
|----------------|------------------------------|--------|---|
| cms.acetennis.ru | Caddy → container X | No Caddy rule exists | ❌ |
| app.acetennis.ru | Caddy → container Y | No Caddy rule exists | ❌ |
| app.spbstairs.info | localhost:8760 | Responds 404 | ⚠️ |
| crm.spbstairs.info | 172.17.0.4:8765 | 172.17.0.4 dead | ❌ |
| # | Проблема | Влияние | Тип |
|---|----------|---------|-----|
| P1 | Missing Caddy routes for tennis | Site unreachable from outside | БЛОКЕР |
| P2 | port 80/443 conflict Caddy vs Traefik | Instability | КРИТИЧНО |
```

## Known edge cases

| Scenario | What to check |
|----------|---------------|
| **Swarm container has no bridge IP** | It's on overlay — use `docker inspect` with `.NetworkSettings.Networks` |
| **Docker API version mismatch** | Traefik v2.4 client (v1.24) vs Docker Engine 29+ (needs 1.40+) |
| **Overlay ingress vs custom overlay** | `10.0.0.x` is ingress, `10.0.2.x` is custom overlay like `swarm-network` |
| **Caddy upstream IP doesn't ping** | ARP shows `<incomplete>` — the IP is not assigned to any container |
| **`docker ps` shows container but `docker inspect` has no IP** | Swarm containers' bridge interface is often empty — use overlay network inspect instead |
