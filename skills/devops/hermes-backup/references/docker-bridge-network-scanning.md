# Docker Bridge Network Scanning (from inside a non-privileged container)

From inside a Docker container without `docker.sock` access, discover sibling containers and the host by scanning the Docker bridge network.

## Principle

All containers on the default `bridge` network are on the same subnet (typically `172.17.0.0/24`). The host is usually `.1`, and containers get sequential IPs (`.2`, `.3`, etc.).

## 1. Find your own IP

```bash
hostname -I
# or
ip addr show | grep -E "inet " | grep -v 127.0.0.1
```

## 2. Find the gateway (host)

```bash
ip route | grep default | awk '{print $3}'
# Usually 172.17.0.1
```

## 3. Scan for open ports on neighbors

Use bash's built-in `/dev/tcp` (no external tools needed):

```bash
# Scan multiple IPs for port 80
for ip in 172.17.0.1 172.17.0.2 172.17.0.4 172.17.0.5; do
  timeout 1 bash -c "echo > /dev/tcp/$ip/80" 2>/dev/null && echo "$ip:80 OPEN" || true
done

# Scan for multiple ports
for port in 80 443 3000 8080 5432 3306 6379; do
  timeout 1 bash -c "echo > /dev/tcp/172.17.0.2/$port" 2>/dev/null && echo "172.17.0.2:$port OPEN" || true
done
```

## 4. Full subnet scan

```bash
for i in $(seq 1 20); do
  for port in 22 80 443 3000; do
    timeout 1 bash -c "echo > /dev/tcp/172.17.0.$i/$port" 2>/dev/null && echo "172.17.0.$i:$port OPEN"
  done
done
```

## 5. Identify web services on discovered containers

```bash
# Check HTTP response headers
curl -sI --connect-timeout 3 http://172.17.0.2/

# Get page content
curl -s --connect-timeout 3 http://172.17.0.2/

# Try common paths
for path in / /api/ /admin/ /health .env config.yaml; do
  code=$(curl -s -o /dev/null -w "%{http_code}" --connect-timeout 2 "http://172.17.0.2${path}")
  echo "$path → HTTP $code"
done
```

## 6. Check host-proxy routing

The Docker host often runs a reverse proxy (Traefik, Caddy, nginx). Test different Host headers:

```bash
for host in "localhost" "app.local" "crm.local" "hermes.local"; do
  code=$(curl -s -o /dev/null -w "%{http_code}" -H "Host: $host" --connect-timeout 2 http://172.17.0.1/)
  echo "Host: $host → HTTP $code"
done
```

## 7. Port scan the host

```bash
for port in 22 80 443 3000 3001 5000 8080 9090 11434; do
  timeout 1 bash -c "echo > /dev/tcp/172.17.0.1/$port" 2>/dev/null && echo "172.17.0.1:$port OPEN"
done
```

## Determine running containers

Cross-reference discovered services with expected Hermes infrastructure:
- **172.17.0.3** is typically `hermes` container (your container)
- **172.17.0.2** is another Hermes or sibling container
- **172.17.0.1** is the Docker host

Non-standard ports (8080, 3000, 5000, 5432, 3306, 6379, 11434) usually indicate other projects or services running alongside.

## Limitations

- Can only see containers on the same Docker network (bridge by default)
- Cannot see containers on isolated networks (compose_*, custom networks)
- The host may block ICMP (ping) but still respond to TCP connections
- `MaxStartups` rate-limiting on SSH may block rapid connection attempts
- No access to `docker ps` or Docker API without socket mount
