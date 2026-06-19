# Client Portal & UI Component Patterns

> Session 2026-06-14: Built and deployed 5-page CRM (index/admin/surveyor/manufacturer/client) with static data layer.

## 1. 14-Dot Status Scale (Client Portal)

A compact visual pipeline showing all 14 stages as dots with done/current/pending states.

### CSS

```css
.status-scale{display:flex;gap:4px;margin:16px 0;overflow-x:auto;padding:4px 0}
.status-dot{flex-shrink:0;width:20px;height:20px;border-radius:50%;background:#e2e8f0;position:relative}
.status-dot.active{background:#3b82f6;box-shadow:0 0 0 3px rgba(59,130,246,0.2)}
.status-dot.current{background:#3b82f6;width:24px;height:24px;box-shadow:0 0 0 4px rgba(59,130,246,0.3)}
.status-dot.done{background:#10b981}
.status-dot-label{font-size:8px;color:#64748b;white-space:nowrap;position:absolute;top:24px;left:50%;transform:translateX(-50%)}
```

### JS

```js
const STAGE_ORDER = ['application','contact','scheduled_measurement','measurement_done',
  'calculation','proposal_sent','proposal_negotiation','agreed','contract','production',
  'delivery','installation','completed'];
// cancelled is excluded from the visual scale (tracked in data but not drawn)

function renderDotScale(currentStatus) {
  const idx = STAGE_ORDER.indexOf(currentStatus);
  return STAGE_ORDER.map((st, i) => {
    let cls = 'status-dot';
    if (i < idx) cls += ' done';
    else if (i === idx) cls += ' current';
    return `<div class="${cls}" title="${STAGE_LABELS[st]}">
      <div class="status-dot-label">${STAGE_LABELS[st].slice(0, 6)}</div>
    </div>`;
  }).join('');
}
```

The label is truncated to 6 chars with `slice(0, 6)`. For longer labels, the full text appears in `title` attribute on hover.

### Progress Bar

```css
.progress-bar{height:8px;background:#f1f5f9;border-radius:10px;overflow:hidden;margin:8px 0}
.progress-bar-fill{height:100%;background:linear-gradient(90deg,#3b82f6,#10b981);border-radius:10px;transition:width 0.5s}
```

```js
const pct = Math.round(((idx + 1) / STAGE_ORDER.length) * 100);
// idx = current stage index in STAGE_ORDER
```

---

## 2. Client Phone Login (Last-10-Digits Normalization)

Users type phone numbers in many formats. Normalize by matching on the last 10 digits:

```js
function login() {
  const raw = document.getElementById('phoneInput').value.replace(/\D/g, '');
  const suffix = raw.slice(-10);
  const client = CLIENTS.find(c => c.phone.replace(/\D/g, '').slice(-10) === suffix);
  if (!client) return showError('Не найдено');
  showOrder(client);
}
```

This handles: `+7 (921) 408-99-90`, `89214089990`, `79214089990`, `9214089990` — all normalize to `9214089990`.

The client portal shows ONLY one order (no list, no kanban). After login, the order screen replaces the login screen entirely:

```js
function showOrder(client) {
  document.getElementById('loginScreen').style.display = 'none';
  document.getElementById('orderScreen').style.display = 'block';
  // render order data...
}
```

---

## 3. Status Badge Color Mapping (Centralized)

A compact mapping function used across all role pages:

```js
function statusBadge(status) {
  const labels = {
    application:'Заявка', contact:'Контакт', scheduled_measurement:'Замер',
    measurement_done:'Замер готов', calculation:'Расчёт',
    proposal_sent:'КП отправлено', proposal_negotiation:'Согласование',
    agreed:'Договорились', contract:'Договор', production:'Производство',
    delivery:'Доставка', installation:'Монтаж', completed:'Завершено',
    cancelled:'Отказ'
  };
  const colors = {
    application:'badge-app', contact:'badge-app',
    scheduled_measurement:'badge-measurement', measurement_done:'badge-measurement',
    calculation:'badge-proposal', proposal_sent:'badge-proposal',
    proposal_negotiation:'badge-production', agreed:'badge-contract',
    contract:'badge-contract', production:'badge-production',
    delivery:'badge-production', installation:'badge-production',
    completed:'badge-completed', cancelled:'badge-cancelled'
  };
  return `<span class="badge ${colors[status] || 'badge-app'}">${labels[status] || status}</span>`;
}
```

CSS badge classes:
```css
.badge{font-size:10px;font-weight:600;padding:2px 10px;border-radius:20px;white-space:nowrap}
.badge-app{background:#f1f5f9;color:#64748b}
.badge-contact{background:#dbeafe;color:#2563eb}
.badge-measurement{background:#fef3c7;color:#d97706}
.badge-proposal{background:#e0e7ff;color:#4338ca}
.badge-contract{background:#d1fae5;color:#059669}
.badge-production{background:#fee2e2;color:#dc2626}
.badge-completed{background:#d1fae5;color:#16a34a}
```

---

## 4. Surveyor Measurement Input Modal

Inline form inside the bottom-sheet modal. The surveyor enters dimensions directly in the client card modal:

```html
<div class="modal-field"><label>Ввести размеры замера</label>
  <input type="number" placeholder="Высота проёма (мм)" id="inp_h">
  <input type="number" placeholder="Ширина проёма (мм)" id="inp_w">
  <input type="number" placeholder="Глубина проёма (мм)" id="inp_d">
  <input type="number" placeholder="Кол-во ступеней" id="inp_st">
  <button class="btn-primary" onclick="saveMeasurement(${client.id})">💾 Сохранить замер</button>
</div>
```

Save handler:
```js
function saveMeasurement(id) {
  const h = document.getElementById('inp_h')?.value;
  const w = document.getElementById('inp_w')?.value;
  const d = document.getElementById('inp_d')?.value;
  if(!h||!w||!d) { alert('Заполните все размеры'); return; }
  alert('✅ Замер сохранён! Высота: '+h+'мм, Ширина: '+w+'мм, Глубина: '+d+'мм');
  document.querySelector('.modal-overlay')?.remove();
  // In production: POST to API
}
```

---

## 5. Multi-Page Verification Workflow

After deploying all 5 pages to nginx:alpine container via volume mount:

```bash
# 1. Copy files to host
sshpass -p 'pass' scp crm-v4.tgz root@host:/root/stairs-frontend/
ssh root@host "cd /root/stairs-frontend && tar xzf crm-v4.tgz && chmod 644 *"

# 2. Remove old container, start new one with volume mount
docker rm -f stairs-frontend 2>/dev/null
docker run -d --name stairs-frontend --restart always \
  -p 8760:80 \
  -v /root/stairs-frontend:/usr/share/nginx/html:ro \
  nginx:alpine

# 3. Verify with HTTP status codes
for page in index.html admin.html surveyor.html manufacturer.html client.html core-data.js; do
  code=$(curl -sk -o /dev/null -w '%{http_code}' "https://app.example.com/$page")
  echo "$page: $code"
done

# 4. Browser snapshot for content check
browser_navigate("https://app.example.com/admin.html")
browser_snapshot()  # verify interactive elements present
browser_vision()    # visual check
```

The volume-mount approach (`-v host/path:/usr/share/nginx/html:ro`) avoids Dockerfile builds for static file updates — just copy new files to the host path and the container picks them up on next request. No restart needed.
