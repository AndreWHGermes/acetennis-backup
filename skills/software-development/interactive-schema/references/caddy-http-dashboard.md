# Caddy deployment for static HTML dashboards

## Serving plain HTTP (no TLS)

When deploying dashboard HTML on a Caddy server that already has `tls internal` blocks on the same port:

### Problem
Caddy auto-enables HTTPS for all server blocks. If port 8080 is used in any block with `tls internal`, Caddy treats port 8080 as HTTPS globally. Even `http://` prefix on the site address won't override this — same-hostname same-port blocks with `tls internal` anywhere in the config will force TLS.

### Solution
1. Use a **different port** (8085) not used by any `tls internal` block
2. Add `auto_https disable_redirects` to global options (prevents HTTP→HTTPS redirect on port 80)
3. Use `http://` prefix in the site address

```caddyfile
{
    email your-email@example.com
    http_port 80
    https_port 443
    auto_https disable_redirects
}

# Dashboard — port 8085, plain HTTP
http://hermes.91.132.57.16.nip.io:8085 {
    reverse_proxy 172.17.0.3:9119
}
```

### Static file serving via subpath
```caddyfile
http://hermes.91.132.57.16.nip.io:8085 {
    handle_path /office/* {
        root * /var/www/dashboard
        file_server
    }
    reverse_proxy 172.17.0.3:9119
}
```

### Deploy HTML to host
```bash
# Encode and upload via SSH
cat local.html | base64 | ssh root@host "base64 -d > /var/www/dashboard/index.html"
```

### Pitfalls
- Port 8080 is auto-HTTPS when ANY block uses `tls internal` on that port — use 8085
- `auto_https off` is NOT a per-site directive (it's global only) — use `auto_https disable_redirects`
- Same hostname can't appear in two blocks with different TLS policies — consolidate into one block with `handle_path`
- `handle_path` strips the matched prefix before passing to `root` — `/office/file.html` becomes `/file.html` relative to root
