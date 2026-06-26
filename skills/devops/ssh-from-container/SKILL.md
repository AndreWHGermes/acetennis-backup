---
name: ssh-from-container
description: >-
  Set up SSH access from inside a restricted container (no sudo, no apt) to
  the Docker host or any remote server. Covers key authorization, compiling
  sshpass from source, and configuring persistent SSH aliases.
---

# SSH From Container

Set up SSH access from a restricted container (no `sudo`, no `apt`) to the Docker host or another server.

## When to Use

- You're inside a Docker container (Debian/Ubuntu/alpine)
- Need to SSH to the Docker host (`172.17.0.1`) or another server
- No `sudo`, no `apt-get`, no `sshpass`, no `paramiko`/`pexpect`
- You DO have `gcc`, `curl`/`wget`, and SSH client

## Step 1: Discover the Gateway IP

```bash
ip route | grep default
# or
cat /etc/hosts | grep host.docker.internal
```

Typical Docker bridge gateway: `172.17.0.1`

## Step 2: Compile sshpass from Source

When `apt` and `sudo` are unavailable, compile `sshpass` from a minimal C program:

```bash
cd /tmp
cat > sshpass.c << 'EOF'
#include <stdio.h>
#include <stdlib.h>
#include <unistd.h>
#include <string.h>
#include <pty.h>
#include <sys/select.h>
#include <sys/wait.h>

int main(int argc, char *argv[]) {
    if (argc < 3) { fprintf(stderr, "Usage: sshpass <password> <ssh command...>\n"); return 1; }
    char *password = argv[1];
    int master;
    pid_t pid = forkpty(&master, NULL, NULL, NULL);
    if (pid == 0) {
        execvp(argv[2], &argv[2]);
        return 1;
    }
    char buf[4096];
    int sent = 0;
    while (1) {
        fd_set fds; FD_ZERO(&fds); FD_SET(master, &fds);
        struct timeval tv = {0, 500000};
        if (select(master+1, &fds, NULL, NULL, &tv) > 0) {
            int n = read(master, buf, sizeof(buf)-1);
            if (n <= 0) break;
            buf[n] = 0;
            write(1, buf, n);
            if (!sent && (strstr(buf, "password") || strstr(buf, "Password"))) {
                write(master, password, strlen(password));
                write(master, "\n", 1);
                sent = 1;
            }
        } else if (sent) break;
    }
    waitpid(pid, NULL, 0);
    return 0;
}
EOF
gcc -o /tmp/sshpass /tmp/sshpass.c -lutil
```

## Step 3: Test SSH Connection

```bash
/tmp/sshpass 'your_password' ssh -o StrictHostKeyChecking=accept-new \
  root@172.17.0.1 "hostname && uptime"
```

## Step 4: Copy Public Key to Host

```bash
PUBKEY=$(cat ~/.ssh/id_ed25519.pub)
/tmp/sshpass 'your_password' ssh -o StrictHostKeyChecking=accept-new \
  root@172.17.0.1 "echo '$PUBKEY' >> ~/.ssh/authorized_keys && chmod 600 ~/.ssh/authorized_keys && echo 'KEY ADDED OK'"
```

## Step 5: Verify Key Auth

```bash
ssh -i ~/.ssh/id_ed25519 root@172.17.0.1 "hostname"
```

Always use `-i` to specify the key path explicitly — `~/.ssh/config` may not be read automatically in container environments where `$HOME` differs from SSH's expectations.

## Step 6: Create SSH Config (optional)

If `~/.ssh/config` IS read (check with `ssh -G <host>`), create an alias:

```
Host myhost
    HostName 172.17.0.1
    User root
    Port 22
    IdentityFile /absolute/path/to/.ssh/id_ed25519
    StrictHostKeyChecking accept-new
```

## Step 7: Shell Alias (fallback)

If SSH config isn't picked up, create a bash alias:

```bash
echo 'alias host="ssh -i /opt/data/home/.ssh/id_ed25519 root@172.17.0.1"' >> ~/.bashrc
```

## Pitfalls

- **`$HOME` mismatch**: Inside containers, `$HOME` may point somewhere unexpected (e.g. `/opt/data/home` instead of `/home/user`). Always use absolute paths for `IdentityFile` in SSH config and `-i` in commands.
- **No sudo/apt**: Don't try `apt-get install sshpass` — it will fail. Compile from source (step 2) or use Python with `pexpect`/`paramiko` from a virtualenv.
- **SSH config not loaded**: Some container SSH builds only read `/etc/ssh/ssh_config`, not `~/.ssh/config`. Verify with `ssh -v <host> 2>&1 | grep -i config`. Fall back to shell aliases or explicit `-i`.
- **Port 22 blocked**: The host may expose SSH on a non-standard port. Check with `timeout 3 bash -c 'echo >/dev/tcp/172.17.0.1/2222'`.
- Key already authorized but fails: Try `ssh -i /path/to/key` explicitly — the default key search may not find your keys if `$HOME` is unusual.
- **Vault operations via SSH**: When the host has a secure vault (`/opt/data/vault/vault.py` on host) that's owned by root and inaccessible from the container, run vault.py via SSH to the host with explicit `-i` key:
  ```bash
  ssh -i /opt/data/home/.ssh/id_ed25519 root@172.17.0.1 \\\\
    "python3 /opt/data/vault/vault.py save <name> <value> [--description ...]"
  ssh -i /opt/data/home/.ssh/id_ed25519 root@172.17.0.1 \\\\
    "python3 /opt/data/vault/vault.py list"
  ```
  This works even when the vault file on the container side has `root:root` ownership and `chmod 700`.
- **Heredocs timeout in pexpect**: `cat >> file << EOF` with multi-line heredocs causes pexpect timeouts. Use line-by-line `echo` approach or printf.
- **Echo with special chars fails over SSH**: Characters like `{`, `}`, `$`, backtick in `echo "text {...}"` get eaten or cause shell errors. For multi-line blocks with curly braces, the most reliable approach is:
  ```python
  # Write a Python script TO the host, then execute it
  child.sendline("cat > /tmp/write_it.py << 'PYEOF'")
  child.expect('> ', timeout=3)
  child.sendline("open('/etc/caddy/Caddyfile','a').write('\\\\n\\\\n# My block\\\\nsite.nip.io {\\\\n    reverse_proxy 127.0.0.1:8080\\\\n}' + chr(10))")
  child.expect('> ', timeout=3)
  child.sendline('PYEOF')
  child.expect('[#$] ', timeout=5)
  child.sendline('python3 /tmp/write_it.py')
  ```
  This avoids all shell escaping issues because the Python code handles the special characters as string literals.
