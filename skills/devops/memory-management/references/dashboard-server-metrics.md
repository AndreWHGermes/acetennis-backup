# Server Metrics Dashboard — Pattern & Checklist

## What to monitor (7 core metrics)

| # | Metric | Source | Bar % of | Warning at | Tooltip |
|---|--------|--------|----------|------------|---------|
| 1 | RAM | /proc/meminfo | total GB | 80%+ | OOM risks with Docker+Hermes on 3.8GB |
| 2 | Disk | df -BG / | total GB | 90%+ | Docker overlay2 main consumer |
| 3 | CPU | /proc/loadavg | load avg | 80%+ | Peaks during LLM inference |
| 4 | Memory | memory tool | char_limit | 80%+ | Agent loses context when full |
| 5 | State.db | os.path.getsize | 1GB threshold | 500MB+ | SQLite session DB, grows per message |
| 6 | Docker | docker system df | disk total | 50%+ | Images+containers accumulate |
| 7 | Inodes | df -i / | total | 80%+ | File creation fails when exhausted |

## (i) Tooltip Pattern

After 3 iterations, the working pattern is JS-positioned tooltips, not CSS ::after:

```css
#infoTooltip { display:none; position:fixed; left:50%; transform:translateX(-50%);
  background:var(--text); color:#fff; font-size:13px;
  padding:14px 18px; border-radius:10px; width:280px; max-width:90vw;
  box-shadow:0 8px 32px rgba(0,0,0,.35); z-index:9999; }
#infoTooltip.show { display:block; }
```

```javascript
document.addEventListener('mouseover', function(e) {
  var dot = e.target.closest('.info-dot');
  if (!dot) { hideTooltip(); return; }
  var tip = document.getElementById('infoTooltip');
  tip.textContent = dot.getAttribute('data-tip');
  var rect = dot.getBoundingClientRect();
  tip.style.top = (rect.bottom + 10) + 'px';  // below the row
  tip.classList.add('show');
});
// Also touchstart handler for mobile
```

Key decisions:
- `position: fixed; left: 50%; transform: translateX(-50%)` — centered horizontally
- `rect.bottom + 10` — under the clicked row vertically
- Separate handler for touchstart (mobile hover doesn't work)
- Single #infoTooltip div reused for all tooltips

Rejected approaches:
- ::after with position:absolute — tied to icon, not centered
- position:fixed top:50% — always same spot, covers other rows
- CSS-only hover — doesn't work on mobile

## Collector: SSH via file (cron-safe)

sshpass -p fails in cron. Use file-based auth:

```python
SSHPASS_FILE = "/tmp/.sshpass_hermes"

def ensure_sshpass_file():
    if not os.path.exists(SSHPASS_FILE):
        with open(SSHPASS_FILE, 'w') as f:
            f.write(SSHPASS)
        os.chmod(SSHPASS_FILE, 0o600)

def run_ssh(cmd, timeout=10):
    ensure_sshpass_file()
    return run(f"sshpass -f {SSHPASS_FILE} ssh ... {HOST} '{cmd}'", timeout)
```

## Docker stats parsing

docker system df: columns TYPE, TOTAL, ACTIVE, SIZE, RECLAIMABLE. SIZE = index 3:

```python
for line in out.split('\n'):
    parts = line.split()
    if len(parts) >= 4 and parts[0] == 'Images':
        result["images"] = parts[3]  # "10.57GB"
```

Dashboard bar: `parseFloat(images) + parseFloat(containers) / diskTotal * 100`.

## User design preferences

- All metrics uniform: [name + %] | [values] | [progress bar] | [(i)]
- (i) on the RIGHT side of the value span
- CPU model shortened: `AMD EPYC 9654 (N cores)` not full string
- Tooltip centered horizontally, BELOW the clicked row
- Tooltip must NOT cover the metric being explained
