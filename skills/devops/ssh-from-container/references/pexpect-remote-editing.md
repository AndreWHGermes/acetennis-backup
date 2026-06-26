# Pexpect Remote Editing Patterns (via SSH from container)

When editing remote files (like Caddyfile) on the Docker host from inside the Hermes container, direct SSH heredocs (`cat >> file << EOF`) **time out** in pexpect because multi-line input delivery doesn't work well with expect patterns.

## The Problem

```python
# ❌ This TIMES OUT in pexpect:
child.sendline("cat >> /etc/caddy/Caddyfile << 'EOF'")
child.expect('> ', timeout=3)  # May or may not get here
child.sendline('sitename.nip.io {')
child.expect('> ', timeout=3)  # Timed out!
child.sendline('}')
child.expect('> ', timeout=3)
child.sendline('EOF')
child.expect('[#$] ', timeout=5)  # Never reached
```

## Safe Pattern: Line-by-Line Echo

```python
lines = [
    '',
    '# Sitename',
    'sitename.nip.io {',
    '    reverse_proxy 172.17.0.3:8097',
    '}',
]
for line in lines:
    # Escape double quotes for shell safety
    safe = line.replace('"', '\\"')
    child.sendline(f'echo "{safe}" >> /etc/caddy/Caddyfile')
    child.expect('[#$] ', timeout=3)
```

This works because each `echo` is a single command with a predictable prompt.

## Safe Pattern: Single printf

For when the block is small and pre-determined:

```python
import shlex

block = """
sitename.nip.io {
    reverse_proxy 172.17.0.3:8097
}
"""

# Use printf with escaped content
child.sendline(f'printf {shlex.quote(block)} >> /etc/caddy/Caddyfile')
child.expect('[#$] ', timeout=5)
```

## Safe Pattern: Write to temp file, then move

For large blocks or multi-line content:

```python
child.sendline("cat > /tmp/caddy-add.txt << 'ENDOFFILE'")
# The key insight: put ALL content on a single sendline by writing to a temp file
# Using a different approach - write the content via echo first
child.expect('[#$] ', timeout=5)

# Write content to temp file line by line:
child.sendline("echo 'sitename.nip.io {' > /tmp/caddy-add.txt")
child.expect('[#$] ', timeout=3)
child.sendline("echo '    reverse_proxy 172.17.0.3:8097' >> /tmp/caddy-add.txt")
child.expect('[#$] ', timeout=3)
child.sendline("echo '}' >> /tmp/caddy-add.txt")
child.expect('[#$] ', timeout=3)

# Then append the temp file:
child.sendline("cat /tmp/caddy-add.txt >> /etc/caddy/Caddyfile")
child.expect('[#$] ', timeout=3)

# Cleanup
child.sendline("rm /tmp/caddy-add.txt")
child.expect('[#$] ', timeout=3)
```

## Verification Pattern

Always validate AND check that Caddy actually loaded the config:

```python
# Validate config
child.sendline('caddy validate --config /etc/caddy/Caddyfile 2>&1; echo VALID_DONE')
child.expect('[#$] ', timeout=10)
out = child.before.decode()
if 'Error' in out:
    print(f'VALIDATION FAILED: {out[-200:]}')
    # Fix the file
else:
    # Reload (prefer systemctl over caddy reload CLI)
    child.sendline('systemctl reload caddy 2>&1; echo RELOAD_DONE')
    child.expect('[#$] ', timeout=5)
    
    # CHECK if reload succeeded!
    child.sendline('systemctl is-active caddy')
    child.expect('[#$] ', timeout=5)
    status = child.before.decode()
    if 'inactive' in status or 'failed' in status:
        # Reload failed - verify config file matches validated version
        # Try restart instead (if reload keeps failing)
        child.sendline('systemctl restart caddy 2>&1')
        child.expect('[#$] ', timeout=10)
```

## Additional Tips

- **Always validate FIRST** before restart/reload — a bad config kills all sites, not just the one you're adding.
- **`systemctl reload` can fail silently** — the old config keeps running. Always check `systemctl is-active caddy` afterward.
- **If reload keeps failing**, try full restart: `systemctl restart caddy`
- **Never `grep -v '^$'` Caddyfile** — empty lines are REQUIRED separators between site blocks. See `static-content-serving` skill for details.
- **Caddy has an admin API at 127.0.0.1:2019** — you can check what config is actually loaded: `curl -s http://127.0.0.1:2019/config/ | python3 -m json.tool`
- **Format before validate**: `caddy fmt --overwrite /etc/caddy/Caddyfile` fixes whitespace issues that can cause parse errors.
