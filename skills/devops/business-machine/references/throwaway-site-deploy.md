# Throwaway Static Site Deployment (No DNS Setup)

For weekend sites, event pages, and temporary informational pages where
setting up proper DNS is overkill.

## Deployment Path

```bash
# 1. Create the site locally
write_file /opt/data/<project>/index.html

# 2. Copy to host
sshpass -p 'PASS' scp index.html root@91.132.57.16:/var/www/<name>/

# 3. Fix permissions (scp may set 600)
ssh root@91.132.57.16 "chmod 644 /var/www/<name>/index.html"
```

## Access URLs

- **Primary (when no DNS):** `http://91.132.57.16:8085/<name>/`
- **nip.io (when DNS pending):** add `name.91.132.57.16.nip.io { tls internal; root * /var/www/name; file_server }` to Caddy
- **Proper domain (when DNS is set):** `https://name.domain.info`

## Caddy Config Pattern

```
http://:8085 {
    root * /var/www
    file_server
}
```

Port 8085 serves everything under /var/www — new projects appear at `/project-name/` without any config changes.

## When NOT to set up DNS

- Site lives < 3 days
- Users access via shared link, not typing
- No SEO/indexing needed (add `noindex, nofollow` meta)
- The user says "пофиг какой домен"

## Prefer this over

- Reg.ru `add_alias` API (buggy for non-reseller accounts — returns NO_PARAM)
- Waiting for DNS propagation (can take hours)
- Creating new Caddy blocks per project (the `:8085` port covers everything)
