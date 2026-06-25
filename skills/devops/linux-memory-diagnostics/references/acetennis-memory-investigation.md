# Acetennis.ru Memory Investigation (2026-06-23)

## Context
Server: acetennis.ru (91.132.57.16), KVM VM, Ubuntu 22.04
Hermes Agent runs in Docker container on this host
SSH from Docker to host: ed25519 key works via IP, NOT via hostname

## Reported problem
User saw 90% RAM usage after a recent memory upgrade. Asked to investigate "кто жрёт оперативку".

## Key commands used
```bash
# From Docker container to host:
ssh -i /opt/data/home/.ssh/id_ed25519 root@91.132.57.16 "free -h"
ssh -i /opt/data/home/.ssh/id_ed25519 root@91.132.57.16 "cat /proc/meminfo"
ssh -i /opt/data/home/.ssh/id_ed25519 root@91.132.57.16 "ps aux --sort=-%mem | head -40"
ssh -i /opt/data/home/.ssh/id_ed25519 root@91.132.57.16 "docker stats --no-stream --format 'table {{.Name}}\t{{.MemUsage}}\t{{.MemPerc}}'"
```

## Raw output snapshot

### free -h
```
Mem:  7.8G total | 1.9G used | 5.7G buff/cache | 5.6G available
Swap: 4.0G total | 1.0M used
```

### Key meminfo values
| Field | Value | Notes |
|---|---|---|
| MemTotal | 8152828 kB (7.8 GiB) | KVM sees all allocated RAM |
| MemAvailable | 5820416 kB (5.6 GiB) | **Real available** — 72% free |
| Cached | 1995832 kB (2.0 GiB) | Page cache |
| Buffers | 1284772 kB (1.3 GiB) | Block buffers |
| SReclaimable | 2742472 kB (2.6 GiB) | Slab reclaimable (dentries/inodes) |
| Slab | 3031568 kB (3.0 GiB) | Total kernel object cache |
| AnonPages | 1309412 kB (1.3 GiB) | Actual anonymous process memory |
| SwapFree | 4193264 kB (4.0 GiB) | ~0 swap used |

### Top processes (host)
| Process | RSS | %MEM |
|---|---|---|
| mysqld (stairs) | 388 MB | 4.7% |
| hermes gateway | 252 MB | 3.0% |
| graphql-engine (Hasura) | 189 MB | 2.3% |
| dockerd | 183 MB | 2.2% |
| next-server (frontend) | 106 MB | 1.2% |
| node dist/main | 103 MB | 1.2% |

### Docker container memory
| Container | Memory |
|---|---|
| hermes | 467 MB |
| stairs-mysql | 387 MB |
| acetennis-hasura | 232 MB |
| acetennis-app | 122 MB |
| acetennis-frontend | 76 MB |
| acetennis-backend | 60 MB |
| acetennis-postgres | 45 MB |

Note: stairs-mysql (387 MB Docker) + mysqld (388 MB host) are the same MySQL process visible from both sides.

## Verdict
✅ **No real memory issue.** 5.6 GiB available (72%). The "90% usage" was `used + buff/cache` from `free -h` being misinterpreted. The 5.7 GiB in buff/cache is normal Linux page cache + slab, which is freed automatically when applications need it.

## Memory upgrade question
User said RAM was increased days ago, but `free -h` shows 7.8 GiB (standard). On KVM VM, RAM increase requires a VM reboot to take effect. Need to confirm expected new size and whether the VM was restarted.
