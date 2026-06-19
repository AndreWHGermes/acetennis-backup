# @AndreStair Reactor — Spam Filtering

## Architecture

@AndreStair is a secondary Telegram **user account** (Telethon, not a bot) used for:
- Allowing trusted contacts (Фёдор, Любовь) to reach the assistant directly
- Forwarding unknown user messages to Андрей's main account

```
andre_listener.py (Telethon, persistent) → pipe (stdout) → andre_reactor.py
                                                              ├── Whitelist → voice reply + notify Андрей
                                                              └── Unknown   → notify Андрей only
```

- Listener health check: `http://127.0.0.1:8770/`
- Start script: `bash /opt/data/scripts/start-andre-listener.sh`
- Watchdog cron: checks port 8770 every 3 min, restarts if dead

## Spam Problem

The account can receive mass spam from:
- Chinese bot networks (加群, 兼职, 20块 patterns)
- Crypto scammers (USDT, BTC, t.me links)
- Generic spam bots (免费查档, 免费看片)

**Without filtering**: the reactor forwards EVERY unknown message to Андрей, flooding his main chat.

## Spam Filter (v1.1)

Added to `andre_reactor.py` — runs **before** any processing:

```python
SPAM_PATTERNS = [
    r'\bUSDT\b', r'\bUSDC\b', r'\bBTC\b', r'\bETH\b',
    r't\.me/\S+',
    r'加群', r'兼职', r'二拾', r'20块', r'一个20',
    r'免费查档', r'免费看片', r'免费搜索',
    r'купил.?usdt', r'продам.?usdt',
]

def is_spam(text, sender_id, sender_username):
    # 1. Chinese-heavy messages (>3 CJK chars, or any CJK in short msg)
    chinese_chars = len(re.findall(r'[\u4e00-\u9fff\uff00-\uffef\u3000-\u303f]', text))
    if chinese_chars > 3 or (chinese_chars > 0 and len(text) < 30):
        return True
    # 2. Known spam patterns
    for pat in SPAM_PATTERNS:
        if re.search(pat, text_lower, flags):
            return True
    # 3. Auto-generated usernames + short messages
    if sender_username and re.match(r'^[a-z]{4,}\d+$', sender_username):
        if len(text) < 20:
            return True
    return False
```

Spam is silently dropped (`🚫 SPAM blocked` log, no forward to Андрей).

## Whitelist

```python
FULL_ACCESS_USERS = {
    432117799: "Фёдор Капитонов",
    655646373: "Любовь Вишнякова",
}
```

Whitelisted users: receive voice replies (Piper TTS) + Андрей gets notified with context.

## When to Update Spam Patterns

- If Андрей reports new spam types reaching him
- Add minimal, specific patterns (not broad regex that could catch legit messages)
- Chinese character threshold (3) is intentionally low — most legit contacts write in Russian
