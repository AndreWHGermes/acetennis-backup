# Docker Port Exposure from Inside a Container

When your booking server runs inside a Docker container (e.g., Hermes container at 172.17.0.3) and the container was started **without** `-p HOST_PORT:CONTAINER_PORT`, the service is inaccessible from outside even though it responds on `localhost:PORT`.

## Quick fix: iptables on the Docker host

If you have SSH root access to the Docker host:

```bash
# 1. Determine the container's IP
docker inspect <container_name> --format '{{.NetworkSettings.Networks.bridge.IPAddress}}'

# 2. Add DNAT rule (maps host:PORT → container:PORT)
iptables -t nat -A DOCKER -p tcp --dport HOST_PORT -j DNAT --to-destination CONTAINER_IP:CONTAINER_PORT

# 3. Add FORWARD ACCEPT rule (allows forwarding to the container)
iptables -A DOCKER -p tcp -d CONTAINER_IP --dport CONTAINER_PORT -j ACCEPT
```

From within the Hermes container, this translates to:

```bash
ssh -o StrictHostKeyChecking=no -i ~/.ssh/id_ed25519 root@172.17.0.1 '
  docker inspect hermes --format "{{.NetworkSettings.Networks.bridge.IPAddress}}"
  iptables -t nat -A DOCKER -p tcp --dport 8110 -j DNAT --to-destination 172.17.0.3:8110
  iptables -A DOCKER -p tcp -d 172.17.0.3 --dport 8110 -j ACCEPT
'
```

## How it works

The Docker host's iptables FORWARD chain is DROP by default. Docker inserts ACCEPT rules only for ports that were explicitly published with `-p` during `docker run`. Our iptables commands add missing rules:

1. **DNAT** — rewrites the destination address of incoming packets from `HOST_IP:HOST_PORT` to `CONTAINER_IP:CONTAINER_PORT`
2. **FORWARD ACCEPT** — allows the forwarded packets through the (otherwise DROP) FORWARD chain

## Verify

```bash
# From the host:
curl -s http://localhost:8110/login.html | head -5

# From external:
curl -s http://PUBLIC_IP:8110/login.html | head -5
```

## Caveats

- **iptables rules are lost on reboot** unless saved (`iptables-save > /etc/iptables/rules.v4`)
- **Docker container restart may change IP** — if the container IP changes, the rule points to a dead end
- **Not for production** — use `docker run -p` or docker-compose port mapping; this is a hotfix for when you can't restart the container
- **Only works if the host's external firewall allows the port** (some providers block everything except 80/443)
