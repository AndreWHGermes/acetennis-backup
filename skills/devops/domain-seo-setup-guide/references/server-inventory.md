# Server Inventory (91.132.57.16)

Last updated: 10.06.2026

## System
- Hostname: acetennis.ru
- OS: Ubuntu (Linux 5.15.0-181-generic)
- CPU: 2 cores, RAM: 3.8 GB (1.0 used, 2.4 available), Swap: 4 GB
- Disk: 79G (66G used, 9.1G free)
- IP: 91.132.57.16/32, Docker networks: 172.17.0.0/16, 172.18.0.0/16

## Services
- **Caddy** v2.11.3 — reverse proxy + Let's Encrypt. Config: /etc/caddy/Caddyfile
- **SSHD** on port 22, **sendmail** on port 25

## Docker Containers
| Container | Status | Ports |
|-----------|--------|-------|
| hermes-gateway | ✅ Up | 0.0.0.0:8642->8642 |
| hermes | 🔄 Restarting | — |
| acetennis-app | ✅ Up | 80/tcp |
| acetennis-hasura | ✅ Up | — |
| acetennis-postgres | ✅ Up | 5432/tcp |
| acetennis-backend | ✅ Up | — |
| acetennis-redis | ✅ Up | 6379/tcp |
| acetennis-frontend | ✅ Up | — |
| open-webui | ❌ Exited | — |

## Docker Compose Files
- /root/acetennis-app/docker-compose.yml
- /root/acetennis-backend/docker-compose.yml
- /root/acetennis-frontend/docker-compose.yml
- /root/acetennis-hasura/docker-compose.yml
- /opt/ai-system/docker-compose.yml (nocodb on :8081)

## Volumes
- budibase_couchdb3_data, budibase_litellm_data, budibase_minio_data, budibase_redis_data
- qdrant_storage, traefik_traefik-acme

## Mounts
- /root/.hermes → /opt/data (Hermes container data — skills, vault, projects)

## Tools on Host
- docker, caddy, curl, wget, git, python3, pip, node, npm
- NOT installed: nginx, php, certbot (not needed — Caddy handles SSL)

## Cron
- Every 4 hours: `shutdown -r` (server reboot)

## Networking
- Ports open: 22(SSH), 25(SMTP), 80(HTTP), 443(HTTPS), 8642(Hermes)
- Firewall blocks forwarded traffic except Docker
- PTR record: 91.132.57.16 → acetennis.ru
