# Server Diagram Deployment Pattern

Deploy interactive HTML/SVG diagrams to the user's server with password protection.

## When to use

- User asks for a large interactive diagram (business process, architecture, flowchart)
- User explicitly says "ссылку, не картинку" (link, not image) for quality/zoom reasons
- Diagram is too large for a static screenshot (loss of detail)

## Deployment workflow

### 1. Build as SVG with viewBox (NOT Canvas)

Canvas with fixed pixel coordinates breaks on mobile. SVG with `viewBox` scales naturally.

```html
<svg viewBox="0 0 1700 620" xmlns="...">
  <!-- blocks, arrows, text -->
</svg>
```

Wrap in a scrollable container for mobile:
```css
#wrap { width: 100%; overflow-x: auto; -webkit-overflow-scrolling: touch; }
svg { min-width: 1100px; width: 100%; height: auto; }
```

### 2. Copy to host via sshpass

From inside Hermes container (`/opt/data/`):
```bash
sshpass -p '@ceTenn1s' ssh -o StrictHostKeyChecking=no root@91.132.57.16 \
  "cat > /root/stairs-frontend/schema/index.html" < /opt/data/stairs-miniapp/schema/index.html
```

The host path (`/root/stairs-frontend/`) is the bind-mount source for the Docker container. Find it with:
```bash
sshpass ... "docker inspect stairs-frontend --format '{{json .Mounts}}' | python3 -m json.tool"
```

### 3. Reload nginx in container

```bash
sshpass ... "docker exec stairs-frontend nginx -s reload"
```

**Pitfall:** Docker rootfs may be read-only. Don't `docker cp` into the container — write to the host bind-mount path instead, then reload.

### 4. Add password protection via Caddy

```bash
# Generate password hash
HASH=$(caddy hash-password -plaintext 'stairs2026')

# Add to Caddyfile inside the site block
app.spbstairs.info {
    basic_auth /schema/* {
        admin $HASH
    }
    reverse_proxy localhost:8760
}

# Reload
caddy reload --config /etc/caddy/Caddyfile
```

**Pitfall:** `basicauth` is deprecated in newer Caddy — use `basic_auth`.

### 5. Verify

```bash
# Without auth — should get 401
curl -sk -o /dev/null -w "%{http_code}" https://app.spbstairs.info/schema/

# With auth — should get 200
curl -sk -u admin:stairs2026 -o /dev/null -w "%{http_code}" https://app.spbstairs.info/schema/
```

## Credentials for this project

- **SSH:** `root@91.132.57.16`, password `@ceTenn1s`
- **Schema URL:** `https://app.spbstairs.info/schema/`
- **Schema auth:** `admin` / `stairs2026`
- **Container:** `stairs-frontend` (nginx:alpine, port 8760)
- **Host mount:** `/root/stairs-frontend/` → container `/usr/share/nginx/html/`
