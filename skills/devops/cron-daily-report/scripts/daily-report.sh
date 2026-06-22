#!/bin/bash
# Daily report v2.0 — multi-model pricing, $→₽ conversion, per-model breakdown
# Canonical copy: skill devops/cron-daily-report/scripts/daily-report.sh
# Runtime: /opt/data/scripts/daily-report.sh → ~/.hermes/scripts/daily-report.sh

export LOG_FILES="/opt/data/logs/agent.log /opt/data/logs/agent.log.1"
export YESTERDAY=$(date -d "yesterday" +%Y-%m-%d)

python3 << 'PYEOF'
import re, os, fileinput, json, urllib.request
from collections import defaultdict
from datetime import datetime

log_files = os.environ.get('LOG_FILES', '/opt/data/logs/agent.log').split()
yesterday = os.environ.get('YESTERDAY', datetime.now().strftime('%Y-%m-%d'))

# ── Exchange Rate (fetch live, fallback to hardcoded) ──
def get_rate():
    try:
        req = urllib.request.Request('https://open.er-api.com/v6/latest/USD', headers={'User-Agent': 'Hermes/1.0'})
        with urllib.request.urlopen(req, timeout=5) as resp:
            data = json.loads(resp.read())
            return data['rates']['RUB']
    except:
        return 80.0  # fallback

USD_TO_RUB = get_rate()

# ── Model Pricing ($ per 1M tokens) ──
# Format: (input_price, cache_price, output_price) in USD
MODEL_PRICES = {
    # V3 models
    'deepseek-chat':          (0.014,  0.014,  0.028),   # V3 — no cache discount
    'deepseek-v3':            (0.014,  0.014,  0.028),
    'deepseek-v3.1':          (0.27,   0.27,   1.10),    # V3.1 — newer, more expensive
    # V4 Flash
    'deepseek-v4-flash':      (0.14,   0.0028, 0.28),
    # V4 Pro
    'deepseek-v4-pro':        (0.435,  0.003625, 0.87),
    # R1 (reasoning)
    'deepseek-r1':            (0.55,   0.55,   2.19),
    # Legacy / fallback
    'deepseek-coder':         (0.14,   0.14,   0.28),
}

# Friendly model names for report
MODEL_NAMES = {
    'deepseek-chat': 'V3',
    'deepseek-v3': 'V3',
    'deepseek-v3.1': 'V3.1',
    'deepseek-v4-flash': 'V4 Flash',
    'deepseek-v4-pro': 'V4 Pro',
    'deepseek-r1': 'R1',
    'deepseek-coder': 'V3 Coder',
}

def get_model_price(model):
    """Return (input_usd, cache_usd, output_usd) for model, or default to V4 Pro."""
    return MODEL_PRICES.get(model, (0.435, 0.003625, 0.87))

def get_model_name(model):
    return MODEL_NAMES.get(model, model)

# ── Parse API calls ──
# Per-model tracking: {model: {'calls': N, 'in': N, 'out': N, 'total': N, 'cache': N}}
model_stats = defaultdict(lambda: {'calls': 0, 'in': 0, 'out': 0, 'total': 0, 'cache': 0})
# Per-session tracking
sessions = defaultdict(lambda: {'calls': 0, 'in': 0, 'out': 0, 'total': 0, 'cache': 0, 'model': ''})

# Regex patterns (same as before)
api_pattern = re.compile(
    r'\[(\d{8}_\d{6}_[a-f0-9]+)\]\s+agent\.conversation_loop:\s+API\s+call\s+#\d+:\s+'
    r'model=(\S+)\s+provider=(\S+)\s+in=(\d+)\s+out=(\d+)\s+total=(\d+)\s+'
    r'latency=[\d.]+s\s+cache=(\d+)/(\d+)'
)
cron_api_pattern = re.compile(
    r'\[(cron_[a-f0-9_]+)\]\s+agent\.conversation_loop:\s+API\s+call\s+#\d+:\s+'
    r'model=(\S+)\s+provider=(\S+)\s+in=(\d+)\s+out=(\d+)\s+total=(\d+)\s+'
    r'latency=[\d.]+s\s+cache=(\d+)/(\d+)'
)

first_msg_pattern = re.compile(
    r'\[(\d{8}_\d{6}_[a-f0-9]+)\] .*? conversation turn: .*? msg=\'(.*?)\''
)
cron_msg_pattern = re.compile(
    r'\[(cron_[a-f0-9_]+)\] .*? msg=\'(.*?)\''
)

first_messages = {}

with fileinput.input(files=log_files) as f:
    for line in f:
        if yesterday not in line:
            continue
        
        # Extract first message
        for pat in [first_msg_pattern, cron_msg_pattern]:
            fm = pat.search(line)
            if fm:
                sid = fm.group(1)
                if sid not in first_messages:
                    msg = fm.group(2)[:120]
                    msg = msg.replace("\\'", "'").replace('\\\\', '\\')
                    first_messages[sid] = msg
        
        # Main sessions
        m = api_pattern.search(line)
        if m:
            sid, model = m.group(1), m.group(2)
            in_t, out_t, total_t = int(m.group(4)), int(m.group(5)), int(m.group(6))
            cache_t = int(m.group(7))
            
            sessions[sid]['calls'] += 1
            sessions[sid]['in'] += in_t
            sessions[sid]['out'] += out_t
            sessions[sid]['total'] += total_t
            sessions[sid]['model'] = model
            sessions[sid]['cache'] += cache_t
            
            model_stats[model]['calls'] += 1
            model_stats[model]['in'] += in_t
            model_stats[model]['out'] += out_t
            model_stats[model]['total'] += total_t
            model_stats[model]['cache'] += cache_t
            continue
        
        # Cron sessions
        cm = cron_api_pattern.search(line)
        if cm:
            sid, model = cm.group(1), cm.group(2)
            in_t, out_t, total_t = int(cm.group(4)), int(cm.group(5)), int(cm.group(6))
            cache_t = int(cm.group(7))
            
            sessions[sid]['calls'] += 1
            sessions[sid]['in'] += in_t
            sessions[sid]['out'] += out_t
            sessions[sid]['total'] += total_t
            sessions[sid]['model'] = model
            sessions[sid]['cache'] += cache_t
            
            model_stats[model]['calls'] += 1
            model_stats[model]['in'] += in_t
            model_stats[model]['out'] += out_t
            model_stats[model]['total'] += total_t
            model_stats[model]['cache'] += cache_t

# ── Cost calculation ──
def calc_cost_usd(tok_in, tok_out, tok_cache, model):
    price_in, price_cache, price_out = get_model_price(model)
    non_cache = tok_in - tok_cache
    usd = (non_cache / 1_000_000 * price_in) + (tok_cache / 1_000_000 * price_cache) + (tok_out / 1_000_000 * price_out)
    return usd

def calc_cost_rub(tok_in, tok_out, tok_cache, model):
    return calc_cost_usd(tok_in, tok_out, tok_cache, model) * USD_TO_RUB

# ── Categorize sessions ──
def categorize(sid, msg):
    ml = msg.lower().strip() if msg else ''
    sl = sid.lower()
    
    if sl.startswith('cron_'):
        if '4df' in sl or 'cleanup' in sl:
            return 'Чистка сервера'
        elif '4c8' in sl or 'wiki' in sl or 'yonote' in sl:
            return 'Обновление Wiki Yonote'
        elif '1fd' in sl:
            return 'Мониторинг супергруппы'
        elif 'c8c' in sl:
            return 'Ежедневный отчёт'
        elif 'col' in sl or 'financ' in sl:
            return 'Финансовый учёт'
        else:
            return 'Cron-задачи'
    
    keywords = {
        'CRM Лестницы / Mini App': ['лестниц', 'crm', 'spbstairs', 'stairs', 'mini app', 'app.spb',
                                      'stair-бизнес', 'amo', 'bitrix', 'index.html', 'core-data',
                                      'канбан', 'статус', 'сделк', 'клиент', 'замерщик', 'изготовител',
                                      'админ', 'рол', 'калькулятор', 'drag-and-drop'],
        'Подключение Telegram user-аккаунта': ['user-аккаунт', 'telethon', 'api_id', 'api_hash',
                                                'andreStair', 'sim-карт', 'номер телефона', '+7',
                                                'my.telegram.org', 'код подтвержден'],
        'Финансы / Отчётность / Бюджет': ['финанс', 'бюджет', 'стоимост', 'рубл', 'экономи',
                                           'daily-report', 'daily report', 'отчёт за день',
                                           'переключен', 'модел', 'протокол'],
        'Теннис / ACE / Миша': ['теннис', 'misha', 'миша', 'ace', 'tennis', 'скидк', 'fetch_discounts'],
        'Архитектура и планирование': ['архитектур', 'планировщик', 'roadmap', 'план работ',
                                        'спланируй', 'структур', 'ai office', 'agentes.md',
                                        'бизнес-машин', 'бизнес машин', 'конституци'],
        'Claude Code / Cloud Code': ['openrouter', 'claude code', 'cloud code', 'claude_deepseek'],
        'Домены / Reg.ru / Timeweb': ['reg.ru', 'regru', 'timeweb', 'домен', 'spbstairs.info',
                                       'beget', 'регистраци', 'dns', 'regru-domain'],
        'TokenDance / Китайские API': ['tokendance', 'китай', 'лин', '灵娟', 'eastai'],
        'VPN / Безопасность': ['vpn', 'туннель', 'прокси', 'безопасност'],
        'Figma / Дизайн': ['figma', 'дизайн', 'макет', 'прототип'],
        'Инфраструктура сервера': ['сервер', 'vault', 'port manager', 'caddy', 'docker', 'контейнер',
                                    'nginx', 'демон', 'памят', 'диск', 'root'],
        'Голосовое приложение (Voice App)': ['voice', 'vosk', 'wake word', 'гермес', 'flutter',
                                              'apk', 'голосов', 'piper', 'stt', 'tts'],
        'Боты и токены': ['stair bot', 'stairsmaster', 'botfather', 'токен бот', 'telegram бот',
                           '@Germes', '@Stairsmaster'],
    }
    
    for topic, words in keywords.items():
        for w in words:
            if w in ml:
                return topic
    return 'Прочие диалоги'

# ── Group by topic ──
topics = defaultdict(lambda: {'calls': 0, 'in': 0, 'out': 0, 'total': 0, 'cache': 0, 'sessions': [], 'models': defaultdict(int)})

for sid, data in sorted(sessions.items(), key=lambda x: x[1]['total'], reverse=True):
    if data['calls'] == 0:
        continue
    msg = first_messages.get(sid, '')
    topic = categorize(sid, msg)
    topics[topic]['calls'] += data['calls']
    topics[topic]['in'] += data['in']
    topics[topic]['out'] += data['out']
    topics[topic]['total'] += data['total']
    topics[topic]['cache'] += data.get('cache', 0)
    topics[topic]['sessions'].append(sid)
    topics[topic]['models'][data['model']] += data['calls']

# ── Totals ──
total_all_calls = sum(t['calls'] for t in topics.values())
total_all_in = sum(t['in'] for t in topics.values())
total_all_out = sum(t['out'] for t in topics.values())
total_all_tokens = sum(t['total'] for t in topics.values())
total_all_cache = sum(t['cache'] for t in topics.values())

# Calculate total cost (not just per-topic — we need per-model accounting)
total_usd = 0.0
for model, ms in model_stats.items():
    total_usd += calc_cost_usd(ms['in'], ms['out'], ms['cache'], model)
total_rub = total_usd * USD_TO_RUB

# ── OUTPUT ──
print(f"\U0001f4cb **Отчёт за {yesterday}**")
print(f"Курс: $1 = {USD_TO_RUB:.2f} \u20bd")
print()

# === SECTION 1: Per-task breakdown ===
sorted_topics = sorted(topics.items(), key=lambda x: x[1]['total'], reverse=True)

for topic, data in sorted_topics:
    # Calculate cost for this topic using its actual model mix
    topic_rub = 0.0
    for sid in data['sessions']:
        sdata = sessions[sid]
        model = sdata.get('model', 'deepseek-v4-pro')
        topic_rub += calc_cost_rub(sdata['in'], sdata['out'], sdata.get('cache', 0), model)
    
    pct = (data['total'] / total_all_tokens * 100) if total_all_tokens > 0 else 0
    cost_pct = (topic_rub / total_rub * 100) if total_rub > 0 else 0
    
    # Emoji by cost share
    if cost_pct >= 40:
        emoji = '\U0001f534'
    elif cost_pct >= 10:
        emoji = '\U0001f7e1'
    elif cost_pct >= 1:
        emoji = '\U0001f535'
    else:
        emoji = '\u26aa'
    
    # Models used in this topic
    model_list = []
    for mdl, cnt in sorted(data['models'].items(), key=lambda x: x[1], reverse=True):
        model_list.append(f"{get_model_name(mdl)}×{cnt}")
    models_str = ", ".join(model_list) if model_list else "?"
    
    print(f"{emoji} **{topic}**")
    print(f"   Вызовов: {data['calls']} | Токенов: {data['total']:,} | **{topic_rub:.0f} \u20bd** ({cost_pct:.1f}%)")
    print(f"   Модели: {models_str}")
print()

# === SECTION 2: Per-model breakdown ===
print("\U0001f4ca **Расход по моделям:**")
sorted_models = sorted(model_stats.items(), key=lambda x: x[1]['total'], reverse=True)

for model, ms in sorted_models:
    if ms['calls'] == 0:
        continue
    usd = calc_cost_usd(ms['in'], ms['out'], ms['cache'], model)
    rub = usd * USD_TO_RUB
    model_pct = (rub / total_rub * 100) if total_rub > 0 else 0
    name = get_model_name(model)
    
    # Cache info if significant
    cache_info = ""
    if ms['cache'] > 0:
        cache_pct = ms['cache'] / ms['in'] * 100 if ms['in'] > 0 else 0
        if cache_pct > 10:
            cache_info = f" (кэш: {cache_pct:.0f}%)"
    
    print(f"• **{name}**: {ms['calls']} вызовов | {ms['total']:,} токенов | **{rub:.0f} \u20bd** ({model_pct:.1f}%){cache_info}")
print()

# === SECTION 3: Totals ===
print(f"\U0001f4b0 **ИТОГО ЗА ДЕНЬ:**")
print(f"\u2022 Обращений к LLM: {total_all_calls}")
print(f"\u2022 Токенов: {total_all_tokens:,} (вх: {total_all_in:,} / вых: {total_all_out:,})")
if total_all_cache > 0:
    cache_pct = total_all_cache / total_all_in * 100 if total_all_in > 0 else 0
    print(f"\u2022 Кэш-хитов: {total_all_cache:,} ({cache_pct:.0f}% от входа)")
print(f"\u2022 Общая стоимость: **~{total_rub:.0f} \u20bd** (${total_usd:.2f})")
print(f"\u2022 Эффективная цена: ${total_usd / total_all_tokens * 1_000_000:.4f} за 1M токенов")

# === SECTION 4: Bar chart by topic cost ===
print()
print("---")
print("\U0001f4ca **Распределение затрат по задачам:**")
for topic, data in sorted_topics:
    topic_rub = 0.0
    for sid in data['sessions']:
        sdata = sessions[sid]
        model = sdata.get('model', 'deepseek-v4-pro')
        topic_rub += calc_cost_rub(sdata['in'], sdata['out'], sdata.get('cache', 0), model)
    cost_pct = (topic_rub / total_rub * 100) if total_rub > 0 else 0
    bar_len = max(1, int(cost_pct / 5))
    bar = '\u2588' * bar_len + '\u2591' * max(0, 20 - bar_len)
    print(f"{bar} {topic}: {topic_rub:.0f} \u20bd ({cost_pct:.1f}%)")

# === SECTION 5: Health check (server status) ===
print()
print("---HEALTH---")
import subprocess, shlex
health = {}
# RAM
try:
    import psutil
    mem = psutil.virtual_memory()
    health['ram_free_mb'] = mem.available // (1024*1024)
    health['ram_pct'] = mem.percent
except:
    r = subprocess.run(['free', '-m'], capture_output=True, text=True)
    for line in r.stdout.splitlines():
        if 'Mem:' in line:
            parts = line.split()
            health['ram_free_mb'] = int(parts[6]) if len(parts) > 6 else 0
            health['ram_total_mb'] = int(parts[1]) if len(parts) > 1 else 0
            health['ram_pct'] = round((1 - health['ram_free_mb']/health['ram_total_mb'])*100, 1)
# Disk
r = subprocess.run(['df', '-h', '/'], capture_output=True, text=True)
for line in r.stdout.splitlines()[1:]:
    parts = line.split()
    if len(parts) >= 5:
        health['disk_used'] = parts[2]
        health['disk_total'] = parts[1]
        health['disk_pct'] = parts[4].rstrip('%')
# Vault
r = subprocess.run(['curl', '-sf', '--max-time', '2', 'http://localhost:8766/health'], capture_output=True, text=True)
health['vault'] = 'ok' if r.returncode == 0 else 'down'
print(json.dumps(health, ensure_ascii=False))

# === SECTION 6: JSON for dashboard ===
print()
print("---JSON_FOR_DASHBOARD---")
import json as j
finance_day = {
    "date": yesterday,
    "usd_to_rub": USD_TO_RUB,
    "total_calls": total_all_calls,
    "total_tokens": total_all_tokens,
    "total_tokens_in": total_all_in,
    "total_tokens_out": total_all_out,
    "total_cache": total_all_cache,
    "total_usd": round(total_usd, 4),
    "total_rub": round(total_rub, 2),
    "models": {},
    "topics": {}
}
for model, ms in model_stats.items():
    if ms['calls'] > 0:
        usd = calc_cost_usd(ms['in'], ms['out'], ms['cache'], model)
        finance_day["models"][get_model_name(model)] = {
            "calls": ms['calls'],
            "tokens": ms['total'],
            "tokens_in": ms['in'],
            "tokens_out": ms['out'],
            "cache": ms['cache'],
            "usd": round(usd, 4),
            "rub": round(usd * USD_TO_RUB, 2)
        }
for topic, data in sorted_topics:
    topic_rub = 0.0
    for sid in data['sessions']:
        sdata = sessions[sid]
        model = sdata.get('model', 'deepseek-v4-pro')
        topic_rub += calc_cost_rub(sdata['in'], sdata['out'], sdata.get('cache', 0), model)
    finance_day["topics"][topic] = {
        "calls": data['calls'],
        "tokens": data['total'],
        "rub": round(topic_rub, 2)
    }
print(j.dumps(finance_day, ensure_ascii=False))
PYEOF
