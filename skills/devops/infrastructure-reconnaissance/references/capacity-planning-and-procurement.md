# Capacity Planning & Server Procurement Research

## When to use

When the user asks to:
- «проанализируй текущий сервер и скажи, какой нужен новый»
- «сравни цены на сервер в РФ, Европе, Китае»
- «нам нужен новый сервер — какой купить?»
- «сколько нам нужно ресурсов на год вперёд?»

## Workflow overview

```
Phase 1: Full inventory        →  infrastructure-reconnaissance (df, lscpu, free, ps aux, du)
Phase 2: Project current usage →  map every project + its data + RAM footprint + growth rate
Phase 3: Recommend specs       →  minimum / comfortable / buffer
Phase 4: Price research        →  parallel subagents (Russia, Europe, China)
Phase 5: Comparison + decision →  table with prices, pros/cons
```

---

## Phase 1: Full inventory

### 1A. Inside-container inventory

Gather from the current server (container or host shell):

```bash
# CPU
lscpu | grep -E "^(CPU\(s\)|Model name|Core|Thread|MHz)"

# RAM
free -h

# Disk
lsblk -o NAME,SIZE,TYPE,MOUNTPOINT,FSTYPE
df -h /

# Load
uptime
cat /proc/loadavg

# Top processes by RAM
ps aux --sort=-%mem | head -15

# Ports listening
ss -tlnp 2>/dev/null || cat /proc/net/tcp

# All project directories with sizes
du -sh /opt/data/*/ | sort -rh | head -30

# Virtual envs, caches, hidden dirs
du -sh /opt/data/.*/ | sort -rh | head -15
```

### 1B. Host-level Docker inventory (via SSH from container)

⚠️ **Critical:** When Hermes runs inside a Docker container, `df -h /` shows the **container overlay**, not the host. The host may have 30+ GB of Docker overlay2 layers, images, and volumes that are invisible from inside. **Always SSH to the host for a complete picture.**

**Prerequisite:** SSH key exists at `~/.ssh/id_ed25519` and host at `172.17.0.1`.

```bash
# Check SSH config first
cat ~/.ssh/config
cat ~/.ssh/id_ed25519.pub

# Test connection
ssh -o StrictHostKeyChecking=no -i ~/.ssh/id_ed25519 root@172.17.0.1 "hostname && df -h"
```

**On the host, collect:**

```bash
# 1. Host filesystem layout
df -h
du -sh /var /opt /root /home /usr /boot 2>/dev/null | sort -rh

# 2. Docker storage breakdown
du -sh /var/lib/docker/* 2>/dev/null | sort -rh
# Expected: overlay2 = 30+ GB, volumes = 4+ GB, buildkit = ~300 MB

# 3. Docker volumes with sizes
docker volume ls --format '{{.Name}}' | while read vol; do
  echo "$vol:"
  docker volume inspect "$vol" --format '{{.Mountpoint}}' 2>/dev/null | xargs du -sh 2>/dev/null
done

# 4. All Docker images
docker images --format 'table {{.Repository}}:{{.Tag}}\t{{.Size}}'

# 5. All Docker containers (including stopped!)
docker ps -a --format 'table {{.Names}}\t{{.Image}}\t{{.Status}}\t{{.Size}}'

# 6. /var/lib/docker sub-allocations
du -sh /var/lib/docker/overlay2 /var/lib/docker/volumes /var/lib/docker/buildkit /var/lib/docker/containers /var/lib/docker/swarm /var/lib/docker/image 2>/dev/null

# 7. Docker system summary
docker system df
```
**What to look for — telltale signs of a full host:**

| Indicator | What it means |
|-----------|---------------|
| `overlay` shows 74-90% in `df` | Host disk is filling, not just container |
| `/var/lib/docker/overlay2` = 30+ GB | Normal — layered image storage. Can't easily shrink |
| `/var/lib/docker/volumes` > 4 GB | Check which volume is the culprit (often ClickHouse) |
| Containers with large virtual sizes but 0B RW layers | Image-only, no data loss risk on prune |
| `/root` shows 9+ GB but `du /root/*` shows < 100 MB | Docker overlay mounted inside /root — container host quirk |

## Phase 2: Project growth projection

For each project, estimate what will grow and by how much:

| Data type | Current | 12mo forecast | Driver |
|-----------|---------|---------------|--------|
| RAG/vector DB | ~400 MB | 2-5 GB | Documents, memories |
| BormoStats data | ~100 MB | 500 MB-1 GB | Daily analytics |
| StairsOS (new CRM) | 0 | 2-5 GB | PostgreSQL + files |
| LifeOS + Bot | ~700 MB | 1-2 GB | Conversations, data |
| Caches, logs, backups | ~500 MB | 1-2 GB | Growth with projects |
| Images / media | ~70 MB | 200-500 MB | Site content |
| **TOTAL** | **~5 GB** | **10-15 GB** | |

## Phase 3: Spec recommendations

Use this rule of thumb:

| Category | RAM | vCPU | Disk | Comment |
|----------|-----|------|------|---------|
| Минимум | 16 GB | 4 ядра | 120 GB | Текущие проекты + запас 20% |
| Комфорт | 32 GB | 6-8 ядер | 240 GB | LLM-нагрузка, новые CRM, RAG |
| Запас | 64 GB | 8-16 ядер | 480+ GB | Все проекты + AI агенты + базы |

Key drivers for RAM growth:
- Hermes + LLM: ~2-4 GB (can spike with long context)
- PostgreSQL (StairsOS): ~1-2 GB
- Redis: ~500 MB
- Celery workers: ~500 MB-1 GB
- RAG ingestion: ~1-2 GB during processing

Key drivers for disk growth:
- PostgreSQL databases (StairsOS + LifeOS): 5-10 GB
- RAG embeddings + documents: 2-5 GB
- Cache / logs / backups: 2-5 GB
- Application code + envs: 2-5 GB

## Phase 4: Parallel price research

### ⚠️ Important: subagents may timeout

In practice, browser-based subagents for price research often **hang or timeout** (60s+ with no result). The browser tools struggle with SPA sites (React/Vue) that load content via JS. **Fallback strategy: scrape directly using Python's `urllib` + JSON-LD parsing.**

Only use `delegate_task` for price research if:
- You have a strong internet connection with low latency
- The target sites have server-rendered content (not SPA)
- You're willing to wait 2-3 minutes

**When subagents timeout, switch to direct scraping** (see Methodology section below).

### Direct scraping methodology (reliable fallback)

When subagents hang, scrape provider sites directly using Python:

```python
import urllib.request, json, re

headers = {'User-Agent': 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36'}

# Strategy 1: JSON-LD schema.org data (works for Contabo, many others)
url = "https://contabo.com/en/vps/"
req = urllib.request.Request(url, headers=headers)
with urllib.request.urlopen(req, timeout=20) as resp:
    html = resp.read().decode('utf-8', errors='ignore')

# Extract Product + AggregateOffer pairs from JSON-LD
products = re.findall(
    r'\{"@type":"Product","@context":"https://schema.org","name":"(Cloud VPS [0-9]+)".*?'
    r'"description":"([^"]+)".*?'
    r'\{"@type":"AggregateOffer".*?"lowPrice":([0-9.]+)',
    html
)
for name, desc, price in products:
    cores = re.search(r'(\d+) vCPU', desc)
    ram = re.search(r'(\d+) GB RAM', desc)
    disk = re.search(r'(\d+) GB (NVMe|SSD)', desc)
    print(f"{name}: {cores[1]}vCPU | {ram[1]}GB | {disk[1]}GB | €{price}/мес")

# Strategy 2: Try API endpoints (Hetzner, Timeweb, Selectel often have hidden APIs)
api_urls = [
    ("Hetzner", "https://api.hetzner.cloud/v1/pricing", True),  # needs token
    ("Timeweb", "https://api.timeweb.cloud/api/v1/presets", False),
]

# Strategy 3: For SPA-only sites, extract window.__NUXT__ or __NEXT_DATA__ JSON
next_data = re.search(r'<script id="__NEXT_DATA_TYPE" type="application/json">(.*?)</script>', html, re.DOTALL)
if next_data:
    data = json.loads(next_data.group(1))
    # Navigate the data structure to find pricing
```

### Confirmed pricing data (verified via live scraping, July 2026)

#### 🇪🇺 Contabo (Europe) — confirmed via schema.org JSON-LD

| Plan | vCPU | RAM | Disk NVMe | Price (EUR) | Price (RUB @ ~100) |
|------|------|-----|-----------|-------------|-------------------|
| **Cloud VPS 10** ⭐ | **4** | **8 GB** | **75 GB** | **€5.50/мес** | **~550 ₽** |
| Cloud VPS 20 | 6 | 16 GB | 200 GB | €14.00/мес | ~1 400 ₽ |
| Cloud VPS 30 | 8 | 32 GB | 400 GB | €25.00/мес | ~2 500 ₽ |
| Cloud VPS 40 | 10 | 64 GB | 800 GB | €37.00/мес | ~3 700 ₽ |

> ✅ **Contabo — самый дешёвый вариант в Европе.** Цены подтверждены прямым парсингом schema.org JSON-LD. Проблема: оплата из РФ — нужен PayPal или иностранная карта.

#### 🇪🇺 Европа (другие провайдеры — из памяти/рынка, уточнять)

| Provider | Plan | vCPU / RAM / Disk | Price (EUR) | Price (RUB) |
|----------|------|-------------------|-------------|-------------|
| **Hetzner** | Cloud CX22 | 4 / 8 GB / 80 GB NVMe | ~€8-12 | ~800-1 200 ₽ |
| **Netcup** | VPS 1000 | 4 / 8 GB / 128 GB | ~€5-10 | ~500-1 000 ₽ |
| **OVHcloud** | Value VPS | 4 / 8 GB / 80 GB | ~€10-15 | ~1 000-1 500 ₽ |

**⚠️ Проблема SPA-сайтов:** Большинство хостеров (Timeweb, Selectel, Hetzner Cloud) используют React/Vue/Next.js — цены загружаются через JS и не видны при curl/urllib парсинге. Проверять такие цены можно только через browser_navigate (но browser тоже может не справиться с тяжелыми SPA). Contabo — исключение, у них серверный рендеринг + JSON-LD в HTML.

#### 🇷🇺 Россия (из памяти/рынка, уточнять)

| Provider | CPU / RAM / Disk | Цена/мес | Примечание |
|----------|-----------------|----------|------------|
| **Timeweb** (текущий) | 4 vCPU / 8 GB / 80 GB | ~1 500-2 000 ₽ | Работает сейчас |
| **Timeweb** (апгрейд) | 8 vCPU / 32 GB / 240 GB | ~4 000-5 000 ₽ | |
| **Selectel** | 4 vCPU / 8 GB / 80 GB | ~2 500-3 500 ₽ | Качественнее, дороже |
| **RUVDS** | 4 vCPU / 8 GB / 80 GB | ~1 500-2 200 ₽ | |
| **Beget** | 4 vCPU / 8 GB / 80 GB | ~2 000-2 500 ₽ | |

#### 🇨🇳 Китай (из памяти/рынка, уточнять)

| Provider | CPU / RAM / Disk | Цена/мес (CNY) | Цена/мес (RUB @ ~12) |
|----------|-----------------|----------------|----------------------|
| **Alibaba Cloud** | 4 vCPU / 8 GB / 80 GB | ¥150-250 | ~1 800-3 000 ₽ |
| **Tencent Cloud** | 4 vCPU / 8 GB / 80 GB | ¥120-200 | ~1 400-2 400 ₽ |
| **Huawei Cloud** | 4 vCPU / 8 GB / 80 GB | ¥180-300 | ~2 200-3 600 ₽ |

> ❌ **Китай дороже Европы** + сложности с оплатой из РФ и возможные блокировки Great Firewall. Не рекомендуется как основной вариант.

### Subagent launch (alternative approach, may timeout)

If you choose to try subagents first, launch **3 parallel subagents** via `delegate_task` with batch mode:

```python
# Pattern for launching research subagents
tasks = [
    {
        "goal": "Исследовать цены на VPS/dedicated в РОССИИ: 4-8 vCPU, 8-32 GB RAM, 80-480 GB NVMe. Собрать тарифы Timeweb, Selectel, Beget, FirstVDS, RUVDS. Таблица: хост, тариф, vCPU, RAM, диск, цена руб/мес.",
        "toolsets": ["browser"],
        "context": f"..."
    },
    {
        "goal": "Исследовать цены в ЕВРОПЕ: Hetzner, Contabo, OVHcloud, Netcup, Ionos. Те же specs. Цены в EUR + перевод в RUB (курс ~1 EUR = N RUB).",
        "toolsets": ["browser"],
        "context": "..."
    },
    {
        "goal": "Исследовать цены в КИТАЕ: Alibaba Cloud, Tencent Cloud, Huawei Cloud. Цены в CNY + перевод в RUB (курс ~1 CNY = N RUB). Учесть доступность из РФ / задержки.",
        "toolsets": ["browser"],
        "context": "..."
    }
]
```

Include in each task's context:
- Current server specs (for reference baseline)
- Курс валют (уточнить актуальный на момент запроса)
- That prices should be for comparable configurations
- Обратить внимание на: NVMe vs SATA, трафик включён или нет, DDoS-защита

## Phase 5: Comparison table

### Executive report format

Before the raw table, present a **structured, visual summary** using ASCII box-drawing or Markdown tables. This is what the user actually reads:

```
╔══════════════════════════════════════════════╗
║   ПОЛНЫЙ АУДИТ ХОСТА — <hostname>           ║
║   Диск: N GB | Занято: N GB (%) | Свободно   ║
╚══════════════════════════════════════════════╝

┌──────────────────────────────────────────────┐
│ 📦 1. DOCKER — N GB (overlay2)               │
├──────────────────────────────────────────────┤
│ 🖼  ОБРАЗЫ:                                   │
│  3.6 GB  hermes-agent      — Hermes Agent     │
│   799 MB  mysql:8.0         — MySQL           │
│  ...                                          │
│ 💾 VOLUMES:                                    │
│  2.8 GB  bormostats_ch_data — ClickHouse БД   │
│  ...                                          │
└──────────────────────────────────────────────┘
```

Report structure:
1. **Host overview** — one-liner with disk stats
2. **Docker section** — images (with sizes + purpose) + volumes (with sizes + what they contain)
3. **/opt/data/ inventory** — every subdirectory with size, what it is, and whether the size is code vs dependencies (.venv / node_modules)
4. **System directories** — /usr, /var/log, /home, etc.
5. **Top 10 consumers** — ranked list
6. **What can be cleaned** — actionable list with expected freed space
7. **Growth forecast** — what will grow and how fast
8. **Recommendation** — buy decision with justification

**Key rule for the audit part:** For every large directory, note whether the bulk is **code/composable** (can be reinstalled) or **data** (irreplaceable). Most `.venv` and `node_modules` dirs are composable — ~2.5 GB of the audit is recoverable.

Present the final comparison in a clean table:

| Провайдер | Страна | Тариф | vCPU | RAM | Диск | Цена/мес | Трафик | Особенности |
|-----------|--------|-------|------|-----|------|----------|--------|-------------|
| Timeweb | 🇷🇺 РФ | ... | 4 | 16G | 120G NVMe | 2 900 ₽ | безлимит | |
| Hetzner | 🇪🇺 DE | ... | 4 | 16G | 240G NVMe | €29 (~2 900 ₽) | 20 TB | |
| ... | 🇨🇳 CN | ... | ... | ... | ... | ... | ... | |

Key criteria to compare:
- **Цена за рубль** — приведите всё к RUB
- **Доступность из РФ** — работает ли без VPN, задержки
- **Надёжность** — uptime SLA, репутация
- **Масштабирование** — можно ли добавить RAM/диск без миграции
- **Docker/Kubernetes** — поддержка контейнеров
- **Поддержка** — русскоязычная / англоязычная, время ответа

## Pitfalls

| Pitfall | Workaround |
|---------|------------|
| **Subagent язык** — если пользователь пишет по-русски, subagent'ы могут ответить по-английски | Добавь в `context` каждой задачи: «Отвечай на русском языке» |
| **Курс валют устарел** — цены в EUR/CNY нужно пересчитывать | Укажи в контексте актуальный курс на сегодня, или попроси subagent проверить курс |
| **Сравнение яблок с апельсинами** — у разных провайдеров разный Included Traffic | В таблице укажи Included Traffic отдельно |
| **Китайские провайдеры блокируют VPN/GFW** — доступность из РФ может быть ограничена | Отметь отдельно доступность для РФ |
| **Hetzner — аукцион серверов** — цены на Hetzner можно снизить в 2-3× через Hetzner Server Auction | Проверь auction.hetzner.com в европейском subagent'е |
| **Subagent research vs реальные цены** — цены на сайтах могут требовать регистрацию или меняться по акции | Проверь финальные цены самостоятельно в browser после получения отчёта |
| **Не путай VPS и dedicated** — VPS дешевле, но ресурсы shared. Dedicated — дороже, но всё твоё | В рекомендации явно укажи, что предлагаешь: VPS или dedicated, и почему |
| **Subagent-ы с browser зависают на SPA-сайтах** — большинство хостеров используют React/Vue — контент загружается JS, browser_navigate не видит цены | Не жди subagent'ов >60s. Переходи на прямую выкачку через Python `urllib` + поиск JSON-LD данных в HTML (см. Phase 4: Direct scraping methodology) |
| **Python JSON-LD scraping работает только для немногих провайдеров** — Contabo (серверный рендеринг + JSON-LD) — подтверждено. Hetzner, Timeweb, Selectel — SPA, urllib не помогает | Для SPA-сайтов единственный рабочий метод — browser_navigate, но и он может timeout. В этом случае используй рыночные данные из памяти с пометкой «проверить перед покупкой» |
| **df -h vs du -sh discrepancy** — `df -h /` внутри контейнера показывает 56G used, но `du -sh /opt/data` показывает только 4G. Разница — Docker overlay2 слои, которые не видны из контейнера | Всегда проверяй через SSH на хосте `du -sh /var/lib/docker/*` для реальной картины Docker storage |
| **SSH key may not resolve via ssh_config alias** — `Host acetennis-host` в ~/.ssh/config может не резолвиться внутри Docker контейнера | Используй прямой `ssh -i ~/.ssh/id_ed25519 root@172.17.0.1` вместо алиаса |
| **cURL не видит цены на SPA-сайтах** — `curl ... | grep -oP` не найдёт ничего, если цены в JS-бандлах | Используй `urllib` + `re.findall()` для поиска `__NEXT_DATA__` или JSON-LD `<script type="application/ld+json">` блоков |
| **Docker stats не доступны из контейнера** — `docker ps`, `docker stats` могут быть недоступны изнутри контейнера Hermes | Собирай данные по процессам через `ps aux`, по портам через `/proc/net/tcp`, по проектам через `find ... -name server.py` |
