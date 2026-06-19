# DPI Environments & VPN Solutions Research

## What DPI Does

Deep Packet Inspection (DPI) by Russian/Chinese ISPs:
- Analyzes **first packets** of connections — VPN handshakes are identifiable
- WireGuard: Fixed handshake pattern (1 initiator → 1 responder message)
- OpenVPN: TLS handshake even on TCP 443 is distinguishable from real HTTPS
- Shadowsocks: Random bytes at start are now fingerprinted
- AmneziaWG: Cloak obfuscation adds delays and fragments packets — harder to fingerprint
- Xray REALITY: Handshake is identical to real HTTPS to a real site — DPI cannot distinguish

## DPI Effectiveness Ranking (RF/CN)

1. 🔴 **OpenVPN** — Blocked. Recognizable TLS handshake even on TCP 443.
2. 🔴 **WireGuard** — Blocked. Fixed 4-packet handshake, easily fingerprinted.
3. 🟡 **Shadowsocks / Outline** — Sometimes works. Recognized by random bytes in session start.
4. 🟢 **AmneziaWG** — Good. Cloak-based obfuscation. Periodic updates needed.
5. 🟢🟢 **Xray + REALITY** — Best. REALITY makes traffic identical to real HTTPS to e.g. microsoft.com.

## REALITY Technical Summary

- From XTLS project (fork of v2ray)
- Server masquerades as a real HTTPS website
- Client does TLS handshake that looks exactly like a browser connecting to that site
- Uses real TLS certificates from the target site (not self-signed)
- No server certificate needed on your box
- Works on any port, but 443 is most natural
- Pending: may eventually be fingerprinted if DPI improves, but currently most robust

## Speed Benchmarks (relative)

- WireGuard (no obfuscation): 900+ Mbps
- AmneziaWG: 700-850 Mbps
- Xray + REALITY: 400-700 Mbps (depends on config and target site)
- Outline/Shadowsocks: 300-500 Mbps
- OpenVPN: 200-400 Mbps

## Client Notes

### iOS
- Shadowrocket: Paid ($2.99), reliable, supports REALITY
- Streisand: Free, open-source, supports REALITY
- FoXray: Free, open-source, supports REALITY — recommend first
- V2Box: Paid, good but costs

### Android
- v2rayNG: Free, open-source, supports REALITY — recommend first
- NekoBox: Fork with more features, also free

### Desktop
- Nekoray: Cross-platform (Win/Mac/Linux), supports REALITY — recommend for desktop
- v2rayN: Windows-only, classic

## Yonote Document

Full research document created during session:
- URL: https://yonote.ru/doc/issledovanie-podnyatie-vpn-servera-na-linux-obhod-blokirovok-rf-AziVs1qFc6
- Collection: "Untitled" (default)
- Contains: 9 sections, full comparison tables, installation commands for all solutions
