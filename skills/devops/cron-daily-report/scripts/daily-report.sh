#!/bin/bash
# Daily report — counts API calls, tokens, costs per session, estimates per task
# Canonical copy: skill devops/cron-daily-report/scripts/daily-report.sh
# Runtime copy: /opt/data/scripts/daily-report.sh → ~/.hermes/scripts/daily-report.sh

# MUST export: Python subprocess reads these via os.environ.get()
export LOG_FILES="/opt/data/logs/agent.log /opt/data/logs/agent.log.1"
export YESTERDAY=$(date -d "yesterday" +%Y-%m-%d)

python3 << 'PYEOF'
import re, os, fileinput
from collections import defaultdict

log_files = os.environ.get('LOG_FILES', '/opt/data/logs/agent.log').split()
yesterday = os.environ.get('YESTERDAY', '2026-06-18')

# Collect API calls per session — now with cache token tracking
sessions = defaultdict(lambda: {'calls': 0, 'in': 0, 'out': 0, 'total': 0, 'cache': 0})

# Main sessions: [20260618_063202_5c310e47] agent.conversation_loop: API call #N: ...
# Actual log line: 2026-06-18 06:32:02,450 INFO [20260618_063202_5c310e47] agent.conversation_loop: API call #1: model=... cache=M/N (P%)
api_pattern = re.compile(
    r'\[(\d{8}_\d{6}_[a-f0-9]+)\]\s+agent\.conversation_loop:\s+API\s+call\s+#\d+:\s+'
    r'model=(\S+)\s+provider=(\S+)\s+in=(\d+)\s+out=(\d+)\s+total=(\d+)\s+'
    r'latency=[\d.]+s\s+cache=(\d+)/(\d+)'
)
# Cron sessions: [cron_4df896fc9c39_20260618_040049] agent.conversation_loop: API call #N: ...
cron_api_pattern = re.compile(
    r'\[(cron_[a-f0-9_]+)\]\s+agent\.conversation_loop:\s+API\s+call\s+#\d+:\s+'
    r'model=(\S+)\s+provider=(\S+)\s+in=(\d+)\s+out=(\d+)\s+total=(\d+)\s+'
    r'latency=[\d.]+s\s+cache=(\d+)/(\d+)'
)

# Get first user message per session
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
        
        # Extract first message per session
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
            sid = m.group(1)
            sessions[sid]['calls'] += 1
            sessions[sid]['in'] += int(m.group(4))
            sessions[sid]['out'] += int(m.group(5))
            sessions[sid]['total'] += int(m.group(6))
            sessions[sid]['model'] = m.group(2)
            sessions[sid]['cache'] += int(m.group(7))
            continue
        
        # Cron sessions
        cm = cron_api_pattern.search(line)
        if cm:
            sid = cm.group(1)
            sessions[sid]['calls'] += 1
            sessions[sid]['in'] += int(cm.group(4))
            sessions[sid]['out'] += int(cm.group(5))
            sessions[sid]['total'] += int(cm.group(6))
            sessions[sid]['model'] = cm.group(2)
            sessions[sid]['cache'] += int(cm.group(7))

# Categorize sessions by session ID and first message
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
        'Настройка ежедневного отчёта / расписания': ['отчёт', 'report', 'расписани', 'cron job',
                                                       'сколько обращений', 'чистку делаешь',
                                                       'напиши отчёт', 'продумай', 'расписание'],
        'Теннис / ACE / Миша': ['теннис', 'misha', 'миша', 'ace', 'tennis', 'скидк', 'fetch_discounts'],
        'Архитектура и планирование': ['архитектур', 'планировщик', 'roadmap', 'план работ',
                                        'спланируй', 'структур', 'ai office', 'agentes.md',
                                        'бизнес-машин', 'бизнес машин', 'конституци'],
        'Claude Code / OpenRouter / Cloud Code': ['openrouter', 'claude code', 'cloud code',
                                                   'claude_deepseek'],
        'Домены / Reg.ru / Timeweb': ['reg.ru', 'regru', 'timeweb', 'домен', 'spbstairs.info',
                                       'beget', 'регистраци', 'dns', 'regru-domain'],
        'TokenDance / Китайские API': ['tokendance', 'китай', 'лин', '灵娟', 'eastai', 'sk-'],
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

# Group by topic
topics = defaultdict(lambda: {'calls': 0, 'in': 0, 'out': 0, 'total': 0, 'cache': 0, 'sessions': []})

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

# deepseek-v4-pro pricing (June 2026): cache-aware
PRICE_IN = 1.0     # ¥ per 1M fresh input tokens
PRICE_CACHE = 0.25  # ¥ per 1M cached input tokens
PRICE_OUT = 8.0     # ¥ per 1M output tokens
CNY_TO_RUB = 12.5

def calc_cost(tok_in, tok_out, tok_cache=0):
    non_cache = tok_in - tok_cache
    cny = (non_cache / 1_000_000 * PRICE_IN) + (tok_cache / 1_000_000 * PRICE_CACHE) + (tok_out / 1_000_000 * PRICE_OUT)
    return cny, cny * CNY_TO_RUB

total_all_calls = sum(t['calls'] for t in topics.values())
total_all_in = sum(t['in'] for t in topics.values())
total_all_out = sum(t['out'] for t in topics.values())
total_all_tokens = sum(t['total'] for t in topics.values())
total_all_cache = sum(t['cache'] for t in topics.values())
total_all_cny, total_all_rub = calc_cost(total_all_in, total_all_out, total_all_cache)

print(f"\U0001f4cb **Отчёт за {yesterday}**")
print()

# Per-task breakdown
sorted_topics = sorted(topics.items(), key=lambda x: x[1]['total'], reverse=True)

for topic, data in sorted_topics:
    _, rub = calc_cost(data['in'], data['out'], data.get('cache', 0))
    pct = (data['total'] / total_all_tokens * 100) if total_all_tokens > 0 else 0
    
    if pct >= 40:
        emoji = '\U0001f534'
    elif pct >= 10:
        emoji = '\U0001f7e1'
    elif pct >= 1:
        emoji = '\U0001f535'
    else:
        emoji = '\u26aa'
    
    print(f"{emoji} **{topic}**")
    print(f"   Вызовов: {data['calls']} | Токенов: {data['total']:,} | {rub:.0f} \u20bd ({pct:.1f}%)")
print()

# Totals
print(f"\U0001f4b0 **ИТОГО ЗА ДЕНЬ:**")
print(f"\u2022 Обращений к LLM: {total_all_calls}")
print(f"\u2022 Всего токенов: {total_all_tokens:,}")
print(f"\u2022 Общая стоимость: **~{total_all_rub:.0f} \u20bd** ({total_all_cny:.1f} \u00a5)")
print(f"\u2022 Курс: 1 \u00a5 \u2248 {CNY_TO_RUB:.0f} \u20bd")

# Bar chart
print()
print("---")
print("\U0001f4ca **Распределение по задачам:**")
for topic, data in sorted_topics:
    _, rub = calc_cost(data['in'], data['out'], data.get('cache', 0))
    pct = (data['total'] / total_all_tokens * 100) if total_all_tokens > 0 else 0
    bar_len = max(1, int(pct / 5))
    bar = '\u2588' * bar_len + '\u2591' * max(0, 20 - bar_len)
    print(f"{bar} {topic}: {rub:.0f} \u20bd ({pct:.1f}%)")
PYEOF
