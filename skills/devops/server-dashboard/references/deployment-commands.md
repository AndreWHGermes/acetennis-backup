# Deployment Reference Commands

## Copy script to server
```bash
scp /opt/scripts/dashboard_api.py root@HOST:/opt/scripts/dashboard_api.py
```

## Systemd service management
```bash
# Create service file
cat > /etc/systemd/system/dashboard-api.service << 'EOF'
[Unit]
Description=Dashboard API — live data on demand
After=network.target docker.service
Wants=docker.service

[Service]
Type=simple
ExecStart=/usr/bin/python3 /opt/scripts/dashboard_api.py
Restart=always
RestartSec=5
User=root

[Install]
WantedBy=multi-user.target
EOF

# Enable and start
systemctl daemon-reload
systemctl enable dashboard-api.service
systemctl start dashboard-api.service

# Check status
systemctl status dashboard-api.service --no-pager

# Restart after update
systemctl restart dashboard-api.service
```

## Caddy reverse proxy
```caddy
# In Caddyfile, BEFORE catch-all handle_path blocks:
reverse_proxy /api/dashboard localhost:8768

# Reload:
caddy reload --config /etc/caddy/Caddyfile
```

## Frontend update (index.html)
```javascript
// Replace:
fetch('/office/data.json?_=' + Date.now())
// With:
fetch('/api/dashboard')
```

## Verification
```bash
# Direct API test
curl -s http://localhost:8768/api/dashboard | python3 -m json.tool | head -10

# Via Caddy
curl -s http://YOUR_HOST:8085/api/dashboard | python3 -c "
import sys,json
d = json.load(sys.stdin)
print(f'Generated: {d[\"generated\"]}')
print(f'RAM: {d[\"server\"][\"ram\"][\"pct\"]}%')
print(f'Disk: {d[\"server\"][\"disk\"][\"pct\"]}%')
print(f'CPU: {d[\"server\"][\"cpu\"][\"load\"]}%')
print(f'Sections: {list(d.keys())}')
"
```

## Metric collection commands reference

| Metric | Command |
|---|---|
| RAM (bytes) | `free -b \| awk 'NR==2{print $2,$3}'` |
| RAM (human) | `free -h \| awk 'NR==2{print $3"/"$2}'` |
| Disk | `df -BG / \| awk 'NR==2{print $3,$2,$5}'` |
| CPU model | `grep 'model name' /proc/cpuinfo \| head -1 \| cut -d: -f2` |
| CPU cores | `nproc` |
| Load average | `cat /proc/loadavg \| awk '{print $1,$2,$3}'` |
| Uptime (seconds) | `awk '{print int($1)}' /proc/uptime` |
| Inodes | `df -i / \| awk 'NR==2{print $3,$2,$5}'` |
| Docker df | `docker system df --format '{{.Type}}\|{{.TotalCount}}\|{{.Size}}\|{{.ReclaimableSize}}'` |
| OS name | `lsb_release -ds` |
| Last reboot | `who -b \| awk '{print $3" "$4}'` |
