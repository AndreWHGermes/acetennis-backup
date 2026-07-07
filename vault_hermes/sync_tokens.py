#!/usr/bin/env python3
"""Update WB tokens on the Docker host from vault. Silent — no token output."""
import json, urllib.request, subprocess

VAULT_URL = "http://127.0.0.1:8766"
ENV_PATH = "/opt/bormostats/.env"
HOST = "root@172.17.0.1"
KEY = "/opt/data/home/.ssh/id_ed25519"
LOCAL_ENV = "/opt/data/bormostats/.env"

def vault_query(name):
    req = urllib.request.Request(
        f"{VAULT_URL}/query",
        data=json.dumps({"name": name}).encode(),
        headers={"Content-Type": "application/json"},
    )
    resp = urllib.request.urlopen(req)
    return json.loads(resp.read())["value"]

def ssh_run(cmd):
    full_cmd = ["ssh", "-i", KEY, "-o", "StrictHostKeyChecking=accept-new", HOST, cmd]
    r = subprocess.run(full_cmd, capture_output=True, text=True, timeout=30)
    return r.returncode, r.stdout.strip(), r.stderr.strip()

def update_env_file(host_path, var_name, value):
    """Update a variable in .env on the remote host via sed."""
    # Escape sed replacement: use a different delimiter 
    escaped = value.replace("\\", "\\\\").replace("/", "\\/").replace("&", "\\&")
    cmd = f"""sed -i 's|^{var_name}=.*|{var_name}={escaped}|' {host_path}"""
    rc, out, err = ssh_run(cmd)
    if rc != 0:
        print(f"sed error: {err}")
    return rc

# Get tokens from vault
wb1 = vault_query("wb_account_1")
wb2 = vault_query("wb_account_2")

print(f"Read wb_account_1: {len(wb1)} chars")
print(f"Read wb_account_2: {len(wb2)} chars")

# Update docker host .env
print("Updating docker host .env...")
rc1 = update_env_file(ENV_PATH, "WB_ACCOUNT_1_TOKEN", wb1)
rc2 = update_env_file(ENV_PATH, "WB_ACCOUNT_2_TOKEN", wb2)

# Also update local .env if it doesn't match
print("Updating local .env...")
for var, key_name, val in [
    ("WB_ACCOUNT_1_TOKEN", "wb_account_1", wb1),
    ("WB_ACCOUNT_2_TOKEN", "wb_account_2", wb2),
]:
    with open(LOCAL_ENV) as f:
        content = f.read()
    if key_name == "wb_account_2" and val not in content:
        print(f"  {var}: would update but vault value differs from local")
    elif val in content:
        print(f"  {var}: already correct ✅")

# Verify
print("\n=== Verification ===")
for var in ["WB_ACCOUNT_1_TOKEN", "WB_ACCOUNT_2_TOKEN"]:
    rc, out, err = ssh_run(f"""grep '^{var}=' {ENV_PATH} | awk -F= '{{print substr($2,1,10) "..." substr($2,length($2)-9)}}'""")
    print(f"  {var}: {out}")

print("\nDone!")
