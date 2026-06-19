---
name: vpn-tunnel-setup
description: "Deploy VPN/tunnel/proxy infrastructure on Linux servers. Covers WireGuard, Xray+REALITY, AmneziaWG, Shadowsocks/Outline — including DPI-aware evaluation, container-capability detection, client config generation, and device provisioning for all major OSes."
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [vpn, tunnel, proxy, wireguard, xray, dpi, network, security, infrastructure]
    related_skills: [docker-container-provisioning, nginx-cloudflare-setup, remote-access-setup]
    pinned: false
---

# 🌐 VPN / Tunnel / Proxy Setup

## Overview

Set up a VPN or tunnel server on a Linux host to provide secure internet access for clients (phones, laptops, desktops) across multiple OSes.

## Core Principle: Know Your Environment First

**BEFORE choosing a solution, always check:**

1. **Am I inside a Docker container?**
   - Run: `cat /proc/1/cgroup | head -5` — if you see `0::/` or `/docker/`, you're in a container
2. **What capabilities do I have?**
   - Run: `cat /proc/self/status | grep CapEff` then decode: `capsh --decode=<hex>` or Python script
   - WireGuard needs: `NET_ADMIN` + `NET_RAW` + kernel module (`CONFIG_WIREGUARD`)
   - OpenVPN needs: `NET_ADMIN` (for TUN interface)
   - Xray/v2ray work in **userspace** — no special capabilities needed ✅
3. **What's the user's country / ISP?**
   - Russia / China → DPI (Deep Packet Inspection) is active — need obfuscation
   - Europe / US → plain WireGuard is fine

### Decision Matrix (Container-aware)

| Environment | Best Choice | Why |
|---|---|---|
| Bare-metal/VPS, no DPI | **WireGuard** | Fastest, simplest |
| Docker container, no DPI | **Xray (VLESS+WebSocket)** or **Shadowsocks** | Works in userspace |
| Docker container, heavy DPI (RF/CN) | **Xray + REALITY** 🥇 | Userspace + best obfuscation |
| Bare-metal, heavy DPI | **Xray+REALITY** 🥇 or **AmneziaWG** 🥈 | Both work, REALITY better |
| Needs simple GUI management | **Outline VPN** (Docker) | Easy, basic obfuscation |

---

## Step 1: Environment Assessment

```bash
# Are we in a container?
cat /proc/1/cgroup 2>/dev/null | head -3

# What capabilities do we have?
cat /proc/self/status | grep CapEff
# Decode bits: capsh --decode=<hex> or Python script

# Is WireGuard module loaded?
lsmod 2>/dev/null | grep wireguard || modinfo wireguard 2>/dev/null

# Available ports?
ss -tuln

# OS info
cat /etc/os-release | head -5
uname -a
```

### Capability Check Script

```python
import os
caps = {
    12: 'NET_ADMIN (needed for WG/OVPN/TUN)',
    13: 'NET_RAW (needed for raw sockets)',
    16: 'SYS_MODULE (needed to load kernel modules)'
}
val = 0x00000000a80425fb  # replace with your CapEff value
for bit, name in caps.items():
    has = bool(val & (1 << bit))
    print(f'  {"✅" if has else "❌"} {name}')
```

---

## Step 2: Choose Solution Based on Assessment

### 🥇 Xray + REALITY (for Docker containers + DPI environments)

**Best for:** Container-hosted, users need to bypass DPI in Russia/China

**Installation:**
```bash
# Install Xray core
bash -c "$(curl -L https://github.com/XTLS/Xray-install/raw/main/install-release.sh)" @ install

# Install 3X-UI panel (Web UI for management)
bash <(curl -Ls https://raw.githubusercontent.com/mhsanaei/3x-ui/master/install.sh)
# Then go to http://<server-ip>:2053 in browser
# Create an inbound with REALITY protocol
```

**REALITY Config Highlights:**
- Set `port: 443` (HTTPS disguise)
- Set `serverName` to a real popular website (e.g., `www.microsoft.com`, `cloudflare.com`)
- REALITY makes handshake indistinguishable from real HTTPS
- Clients: v2rayNG (Android), Streisand/FoXray (iOS), Nekoray (Windows/macOS), Nekoray (Linux)

**3X-UI creates client configs** — just scan QR or copy link from dashboard.

### 🥈 Xray + VLESS + WebSocket + TLS (for Docker, moderate DPI)

If REALITY seems complex, VLESS+WS+TLS is simpler and still solid.

**Port:** 443 (behind nginx/caddy as path-based routing) or standalone.

### 🥉 Outline VPN (for quick setup, low DPI risk)

**One-liner install (needs Docker access from host OR a container with NET_ADMIN):**
```bash
sudo bash -c "$(wget -qO- https://raw.githubusercontent.com/Jigsaw-Code/outline-server/master/src/server_manager/install_scripts/install_server.sh)"
```

**Pros:** Outline Manager app for Desktop — GUI, simple, QR codes for clients
**Cons:** Weak obfuscation, detected by advanced DPI

### ❌ WireGuard (bare-metal only)

**Not usable from inside Docker container** without `NET_ADMIN` + kernel module.
If on bare-metal:

```bash
apt update && apt install -y wireguard
wg genkey | tee /etc/wireguard/private.key | wg pubkey > /etc/wireguard/public.key
# Create /etc/wireguard/wg0.conf
systemctl enable --now wg-quick@wg0
```

**WG-Easy Web UI (if you control the host):**
```bash
docker run -d \
  --name=wg-easy \
  -e WG_HOST=<server-ip> \
  -e PASSWORD=<password> \
  -v ~/.wg-easy:/etc/wireguard \
  -p 51820:51820/udp \
  -p 51821:51821/tcp \
  --cap-add=NET_ADMIN \
  --cap-add=SYS_MODULE \
  --sysctl="net.ipv4.conf.all.src_valid_mark=1" \
  --sysctl="net.ipv4.ip_forward=1" \
  weejewel/wg-easy
```

---

## Step 3: Security Hardening

### Port Selection
- **Best: 443/TCP or UDP** — looks like HTTPS to DPI
- Avoid standard VPN ports (51820, 1194, etc.) — they're fingerprinted

### Fail2ban
```bash
apt install fail2ban
```

### Firewall (minimum)
```bash
# Allow only SSH + your VPN port
iptables -A INPUT -p tcp --dport 22 -j ACCEPT
iptables -A INPUT -p tcp --dport 443 -j ACCEPT
iptables -A INPUT -m state --state ESTABLISHED,RELATED -j ACCEPT
iptables -P INPUT DROP
```

### Disable IPv6 (prevents DNS leaks)
```bash
sysctl -w net.ipv6.conf.all.disable_ipv6=1
echo "net.ipv6.conf.all.disable_ipv6 = 1" >> /etc/sysctl.conf
```

### Kill Switch (client side)
- WireGuard: `Table = auto` + iptables rules in PostUp
- Xray: Not needed — client routes only proxy traffic by default
- AmneziaWG: Built-in kill switch
- Outline: Client-side setting

---

## Step 4: Client Provisioning

### Supported Devices & Clients

| OS | Xray+REALITY | WireGuard | Outline | AmneziaWG |
|---|---|---|---|---|
| **Android** | v2rayNG / NekoBox (Play Market) | WireGuard (Play Market) | Outline Client | AmneziaVPN |
| **iOS** | Streisand / FoXray / Shadowrocket | WireGuard (App Store) | Outline Client | AmneziaVPN |
| **Windows** | Nekoray / v2rayN | WireGuard Client | Outline Client | AmneziaVPN |
| **macOS** | Nekoray / V2RayU | WireGuard Client | Outline Client | AmneziaVPN |
| **Linux** | Nekoray / Qv2ray | wg-quick | Outline (Snap) | AmneziaVPN |

### Config Delivery
- **Best:** QR code in Web UI (3X-UI / WG-Easy) — scan with phone camera
- **Fallback:** Copy config file content → send via Telegram MEDIA: as .conf file
- **For iOS clients:** Some require importing via app's config import feature

---

## Step 5: Validation Checklist

- [ ] Client connects to server
- [ ] External IP shows server's IP (not client's local IP)
  ```bash
  curl -s https://ifconfig.me
  ```
- [ ] No DNS leaks
  ```bash
  # Visit https://dnsleaktest.com or https://ipleak.net in browser
  # Or CLI: dig +short whoami.akamai.net @resolver1.opendns.com
  ```
- [ ] IPv6 disabled (check at https://ipleak.net)
- [ ] Kill switch works (disable VPN → no internet)
- [ ] Multi-device works (phone + laptop simultaneously)

---

## Common Pitfalls

### 🚫 Docker container + WireGuard
**Pitfall:** Installing `wireguard` package inside container fails or wg-quick can't create interface.
**Fix:** Don't use WireGuard from containers. Use Xray or Shadowsocks (userspace).

### 🚫 DPI blocking in Russia
**Pitfall:** Setting up plain WireGuard or OpenVPN — blocked within days.
**Fix:** Always use REALITY or AmneziaWG. Never use default ports.

### 🚫 Port 443 already in use
**Pitfall:** Web server already on 443, can't run VPN on same port.
**Fix:** 
- Xray: Use VLESS+WebSocket path-based routing behind nginx/caddy (`/vpn` path)
- Or use a different high port (8443, 9443, >30000)

### 🚫 iOS client issues
**Pitfall:** Shadowrocket requires paid license. Streisand is free but may need TestFlight.
**Fix:** Use FoXray (free, no paid features) as the first recommendation for iOS.

### 🚫 No response after installation
**Pitfall:** Firewall on host is blocking the port.
**Fix:** Check with `curl localhost:<port>` and externally with online port checker.

---

## References

See `references/solutions-comparison.md` for the full research document with comparison tables, DPI effectiveness ratings, and speed benchmarks.
