#!/usr/bin/env python3
"""Gather comprehensive info about tennis containers and services."""
import subprocess, json

ssh_base = ["ssh", "-o", "StrictHostKeyChecking=no", "-o", "ConnectTimeout=15",
            "-i", "/opt/data/home/.ssh/id_ed25519", "root@172.17.0.1"]

def run(cmd_list):
    full = ssh_base + cmd_list if isinstance(cmd_list, list) else ["ssh"] + cmd_list
    r = subprocess.run(full, capture_output=True, text=True, timeout=20)
    return r.stdout.strip() or r.stderr.strip()

# Get all tennis container details
containers = ["acetennis-hasura_acetennis-hasura", "acetennis-app_acetennis-app",
              "acetennis-backend_acetennis-backend", "acetennis-frontend_acetennis-frontend",
              "acetennis-backend_acetennis-redis", "acetennis-hasura_acetennis-postgres"]

for name in containers:
    print(f"\n{'='*60}")
    print(f"КОНТЕЙНЕР: {name}")
    print('='*60)
    
    # Get full container config via docker inspect
    cmd = f"docker inspect $(docker ps --format '{{{{.Names}}}}' | grep '^{name}' | head -1) 2>/dev/null"
    full_cmd = ssh_base + [f'docker inspect $(docker ps --format "{{{{.Names}}}}" | grep "^{name}" | head -1) 2>/dev/null | python3 -c \'import sys,json; d=json.load(sys.stdin); c=d[0]["Config"]; hc=d[0]["HostConfig"]; ns=d[0]["NetworkSettings"]; print(f"Image: {c.get(\\"Image\\",\\"?\\")}"); print(f"ExposedPorts: {list(c.get(\\"ExposedPorts",{}).keys())}"); print(f"IP: {ns.get(\\"IPAddress",\\"?\\")}"); print(f"RestartPolicy: {hc.get(\\"RestartPolicy",{}).get(\\"Name",\\"none\\")}"); print(f"NetworkMode: {hc.get(\\"NetworkMode",\\"default\\")}"); env = [e for e in c.get("Env",[]) if "HASURA" in e.upper() or "PORT" in e.upper() or "HOST" in e.upper() or "PG" in e.upper() or "DB" in e.upper() or "URL" in e.upper()]; [print(f"Env: {e}") for e in env[:15]]\' 2>/dev/null']
    
    result = subprocess.run(full_cmd, capture_output=True, text=True, timeout=20)
    print(result.stdout.strip() or result.stderr.strip()[:200])

print(f"\n{'='*60}")
print("DNS / URL")
print('='*60)
# Check DNS
for url in ["acetennis.ru", "www.acetennis.ru"]:
    r = run(["host", url])
    print(f"  {url}: {r}")

# Check actual site response
r = run(["curl", "-sI", "http://acetennis.ru"])
print(f"\n  acetennis.ru headers: {r[:200]}")
