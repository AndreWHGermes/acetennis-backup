#!/usr/bin/env python3
"""Apply CPU/memory limits to the Hermes container via SSH on host."""
import subprocess, json, sys

ssh_cmd = [
    "ssh", "-o", "StrictHostKeyChecking=no", "-o", "ConnectTimeout=10",
    "-i", "/opt/data/home/.ssh/id_ed25519",
    "root@172.17.0.1"
]

# Step 1: Apply CPU limit only (memory needs special handling)
cmd = ssh_cmd + ['docker update --cpus="2.5" hermes']
r = subprocess.run(cmd, capture_output=True, text=True, timeout=15)
print("CPU LIMIT:", r.stdout or r.stderr)

# Step 2: Check if memory swap is already set
cmd2 = ssh_cmd + [
    'docker inspect hermes --format "{{json .HostConfig}}" | python3 -c '
    '"import sys,json; d=json.load(sys.stdin); '
    'print(\\\"MemorySwap: {}\\\".format(d.get(\\\"MemorySwap\\\",0))); '
    'print(\\\"Memory: {}\\\".format(d.get(\\\"Memory\\\",0)))\"'
]
r2 = subprocess.run(cmd2, capture_output=True, text=True, timeout=15)
print("SWAP CHECK:", r2.stdout or r2.stderr)

# Step 3: Try setting memory with memoryswap
cmd3 = ssh_cmd + ['docker update --memory="6G" --memory-swap="6G" hermes']
r3 = subprocess.run(cmd3, capture_output=True, text=True, timeout=15)
print("MEMORY LIMIT:", r3.stdout or r3.stderr)

# Step 4: Verify
cmd4 = ssh_cmd + [
    'docker inspect hermes --format "{{json .HostConfig}}" | python3 -c '
    '"import sys,json; d=json.load(sys.stdin); '
    'print(\\\"FINAL: CPUs={} Mem={} MB MemorySwap={} MB\\\".format('
    'd.get(\\\"NanoCpus\\\",0)/1e9, '
    'd.get(\\\"Memory\\\",0)/1024/1024, '
    'd.get(\\\"MemorySwap\\\",0)/1024/1024))\"'
]
r4 = subprocess.run(cmd4, capture_output=True, text=True, timeout=15)
print("VERIFY:", r4.stdout or r4.stderr)
