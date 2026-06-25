# Docker DNAT Port Hijacking — Debugging Reference

## Symptom

A process (Caddy, nginx) is confirmed listening on port 80:

```text
$ ss -tlnp | grep ':80 '
LISTEN 0  4096  *:80  *:*  users:(("caddy",pid=1234,fd=6))
```

`nc` shows connection succeeds:

```text
$ nc -zv 127.0.0.1 80
Connection to 127.0.0.1 80 port [tcp/http] succeeded!
```

But `curl` hangs forever receiving zero data:

```text
$ curl -v http://127.0.0.1/
*   Trying 127.0.0.1:80...
* Connected to 127.0.0.1 (127.0.0.1) port 80 (#0)
> GET / HTTP/1.1
> Host: 127.0.0.1
> User-Agent: curl/7.81.0
> Accept: */*
>
[ hangs here until timeout ]
```

Even Python socket with `select()` gets no data:

```text
SELECT TIMEOUT - no data
```

## Root Cause

Docker's nftables/iptables DNAT rules redirect traffic **before** it reaches the host process, even when both are on the same machine. The kernel applies NAT in the `PREROUTING` chain before routing, so packets to `127.0.0.1:80` get DNAT'd to `172.x.x.x:80` (a Docker container) before the host process ever sees them.

## Diagnosis Pipeline

```bash
# 1. Confirm process is listening on the port
ss -tlnp | grep ':80 '

# 2. Check nftables for DNAT rules
nft list ruleset | grep 'tcp dport 80'

# 3. Or check iptables NAT table
iptables -t nat -L PREROUTING -n -v | grep ':80 '

# 4. Find what Docker container/service owns the rule
docker ps --format 'table {{.Names}}\t{{.Ports}}\t{{.Image}}'
docker service ls  # Swarm services
docker stack ps <stack_name>  # Swarm stack services

# 5. Identify the culprit from the DNAT target IP
nft list ruleset | grep 'dnat to '

# Look for: tcp dport 80 dnat to 172.18.0.2:80
# Then: docker inspect 172.18.0.2 or check which container has that IP
```

## Common Culprits

| What | How to identify | Fix |
|------|----------------|-----|
| **Old Traefik v2.x in Docker Swarm** | `docker service ls` shows `traefik`; `docker stack ls` shows a traefik stack | `docker service rm traefik_traefik` (removes the service + its DNAT rules) |
| **Standalone Docker container with host port mapping** | `docker ps` shows `0.0.0.0:80->80/tcp` | `docker stop <container>` or remove the port mapping and restart |
| **docker-proxy leftover** | After removing a container/service, rules may persist if the container had `network_mode: host` | Restart Docker daemon (`systemctl restart docker`) — last resort |

## Recovery Steps

```bash
# 1. Remove the offending Swarm service
docker service rm traefik_traefik

# 2. OR remove the container
docker stop <container>

# 3. Restart your intended reverse proxy
systemctl restart caddy

# 4. Verify traffic now reaches the host process
curl -s -D- http://127.0.0.1/ -H 'Host: your-domain.nip.io'
# Expected: HTTP/1.1 200 OK, Server: Caddy (not Traefik)
```

## Prevention

- Before deploying a new reverse proxy, audit port availability with both `ss` (is a process listening?) **AND** `nft list ruleset | grep 'tcp dport <port>'` (are there DNAT rules?).
- Document which ports are claimed by Docker so future deploys don't silently conflict.
- If Traefik is no longer needed, remove it cleanly via `docker service rm` — just stopping it isn't enough because the DNAT rules persist.
- When migrating from one reverse proxy to another on the same ports, remove the old one's Docker resources before starting the new one.
