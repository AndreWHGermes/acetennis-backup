# Docker Network Investigation from Inside a Container

When you're inside a non-privileged Hermes Agent Docker container and need to discover sibling containers, the host system, or network services — without `docker.sock`, `nsenter`, or root privileges.

## Prerequisites

- Working `curl`, `bash`, and `ping` inside the container
- The container is on a Docker bridge network (default: `172.17.0.0/24`)
- `/dev/tcp` is available in bash (standard in most Docker images)

## Discovery Workflow

### 1. Find your own IP

```bash
hostname -I
# or
cat /etc/hosts | grep $(hostname)
```

### 2. Find the Docker gateway (host)

Usually `172.17.0.1`:

```bash
ip route | grep default | awk '{print $3}'
# or
ping -c 1 172.17.0.1 && echo "Gateway reachable"
```

### 3. Scan the Docker bridge subnet for live hosts

```bash
for i in $(seq 1 20); do
  timeout 1 bash -c "echo > /dev/tcp/172.17.0.$i/80" 2>/dev/null && echo "172.17.0.$i:80 OPEN"
  timeout 1 bash -c "echo > /dev/tcp/172.17.0.$i/22" 2>/dev/null && echo "172.17.0.$i:22 OPEN"
done
```

### 4. Port-scan a discovered host

```bash
for port in 22 80 443 3000 8000 8080 8443 9090 5432 3306 6379 11434 5000 9000; do
  timeout 1 bash -c "echo > /dev/tcp/172.17.0.X/$port" 2>/dev/null && echo "172.17.0.X:$port OPEN"
done
```

### 5. Identify the service on an open port

```bash
curl -sI --connect-timeout 3 http://172.17.0.X/ | head -15
```

Check the `Server:` header, response body, and content type.

### 6. Extract data from neighboring web containers

```bash
# Static HTML
curl -s --connect-timeout 3 http://172.17.0.X/

# If JS-based "database" (common in single-page apps)
curl -s --connect-timeout 3 http://172.17.0.X/core-data.js

# Check for API endpoints
for path in /api/ /api/v1/ /health /status /config /admin/; do
  code=$(curl -s -o /dev/null -w "%{http_code}" http://172.17.0.X$path)
  echo "$path -> $code"
done
```

### 7. Check host gateway for proxy/routing

```bash
# Host on port 80/443
curl -sI http://172.17.0.1/

# Maybe a reverse proxy — try different Host headers
for host in localhost app crm api server docker; do
  curl -s -H "Host: $host" http://172.17.0.1/ | head -3
done
```

## Limitations

- **No Docker socket** → cannot use `docker ps`, `docker exec`, or any Docker API
- **No root** → cannot `mount` block devices, `nsenter` to host, or install packages
- **No `nmap`** → use bash `/dev/tcp` port probing (slow but works)
- **No `arp`** → use `ping` sweep to discover live hosts
- **Host services on custom ports** → need to scan the whole gateway IP

## Common Findings

| IP Range | Typical occupant |
|----------|-----------------|
| `172.17.0.1` | Docker gateway / host system |
| `172.17.0.2` | First sibling container |
| `172.17.0.3+` | Additional siblings (you're one of these) |

## What to do When You Find Something

1. Download all static files for offline analysis
2. Look for "database" JS files (e.g. `core-data.js`, `data.js`, `app-data.js`) — client-side SPA apps often embed the full dataset as a JS constant
3. Check the HTML for API call patterns, fetch URLs, and backend endpoints
4. If there's no backend API, the app may be entirely client-side — the JS file IS the database
