# BormoStats Proxy Setup — nginx + Auth + Frontend

## Architecture

```
Internet → Host:8101 → docker-proxy → nginx:8080 → backend:8000
                                         └→ /usr/share/nginx/html/ui/ (React SPA)
```

## Port

Dedicated port: **8101**. Registered in port registry at `/opt/hermes/data/registry/ports.md` as `active`.

URL: `http://bormo.91.132.57.16.nip.io/ui/` (via host nginx → port 8101 → docker nginx)

## nginx docker-compose Configuration

The proxy service in `infra/docker/docker-compose.yml` needs these volume mounts:

```yaml
proxy:
  volumes:
    - ../nginx/nginx.conf:/etc/nginx/nginx.conf:ro
    - ../nginx/certs:/etc/nginx/certs
    - ../nginx/.htpasswd:/etc/nginx/.htpasswd:ro          # basic auth
    - ../../frontend/dist:/usr/share/nginx/html/ui:ro      # React SPA
```

The default BormoStats docker-compose only mounts nginx.conf and certs. The `.htpasswd` and `frontend/dist` mounts must be **manually added** after deploying.

## nginx.conf

```nginx
worker_processes auto;
pid /tmp/nginx.pid;
events { worker_connections 2048; }

http {
  include /etc/nginx/mime.types;
  default_type application/octet-stream;
  server_tokens off;
  sendfile on;
  tcp_nopush on;
  keepalive_timeout 65;
  client_max_body_size 10m;

  map $http_upgrade $connection_upgrade {
    default upgrade;
    "" close;
  }

  upstream backend_upstream {
    server backend:8000;
    keepalive 32;
  }

  server {
    listen 8080;
    listen [::]:8080;

    # Frontend static files
    location /ui/ {
      auth_basic "BormoStats Dashboard";
      auth_basic_user_file /etc/nginx/.htpasswd;
      alias /usr/share/nginx/html/ui/;
      index index.html;
      try_files $uri $uri/ /ui/index.html;
    }

    # Root → redirect to UI
    location = / {
      return 301 /ui/;
    }

    # API proxy (also auth-protected)
    location /api/ {
      auth_basic "BormoStats Dashboard";
      auth_basic_user_file /etc/nginx/.htpasswd;
      proxy_http_version 1.1;
      proxy_set_header Host $host;
      proxy_set_header X-Real-IP $remote_addr;
      proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
      proxy_set_header X-Forwarded-Proto http;
      proxy_pass http://backend_upstream;
    }

    # Health (no auth — for docker healthcheck)
    location /health {
      auth_basic off;
      proxy_pass http://backend_upstream;
    }
    location /ready {
      auth_basic off;
      proxy_pass http://backend_upstream;
    }
  }
}
```

## Basic Auth

- **Login:** `admin`
- **Password:** `BormoStats2026`
- **File:** `/opt/bormostats/infra/nginx/.htpasswd`

Created with:
```bash
openssl passwd -apr1 BormoStats2026
```

## Frontend Build

The React SPA must be built before the proxy starts:
```bash
cd /opt/bormostats/frontend
npm install
npm run build
# Output: dist/index.html + dist/assets/
```

## External Access (nip.io)

On the host nginx (`/etc/nginx/sites-enabled/bormo`), add a reverse proxy:

```nginx
server {
    listen 80;
    server_name bormo.91.132.57.16.nip.io;

    location / {
        proxy_pass http://127.0.0.1:8101;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_set_header Authorization $http_authorization;
        proxy_pass_header Authorization;
    }
}
```

`nip.io` resolves `*.<ip>.nip.io` → `<ip>`, so `bormo.91.132.57.16.nip.io` → `91.132.57.16`.

## Known Issues

| Problem | Cause | Fix |
|---------|-------|-----|
| 403 after auth | htpasswd file not mounted in container | Add volume mount to docker-compose and recreate proxy |
| UI 404, not 401 | Frontend not built or not mounted | Build frontend, add dist volume mount |
| "No such file or directory" for htpasswd | nginx container is `read_only: true`, `docker cp` fails | Config files must be mounted via docker-compose volumes, not copied after start |
| Proxy won't start | Depends on backend healthy → backend crashes | Fix Redis password first |
| Port 8101 unreachable from internet | Firewall or domain not configured | Use nip.io domain or add host nginx reverse proxy on port 80 |
