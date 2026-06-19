# Voice Relay Bot — MacroDroid + Cloudflare Tunnel + Flask Proxy

## Architecture

```
User says "Hey Google, Гермес" 
    → Google Assistant wakes
    → MacroDroid triggers on command "Гермес"
    → MacroDroid sends HTTP GET to Cloudflare Tunnel URL
    → Cloudflare forwards to local Flask proxy (port 5555)
    → Flask checks text for "Гермес" / "Hermes" wake word
    → If wake word found: forwards to Telegram Bot API
    → I (Hermes Agent) receive the message, process, reply as voice
    → User hears reply in headphones via Telegram
```

## Components

### 1. MacroDroid (Android)
- **Trigger:** Google Assistant command "Гермес"
- **Action:** HTTP GET request to Cloudflare Tunnel URL
- **URL:** `https://<tunnel>.trycloudflare.com/send?text=[dictated_text]`
- **Dictation:** MacroDroid automatically enables dictation after trigger fires

### 2. Flask Proxy Server
Runs on the server, receives text from MacroDroid, filters for wake word, forwards to Telegram.

```python
from flask import Flask, request
import requests
import re

app = Flask(__name__)

BOT_TOKEN = "8887...T_ID = 399924132

@app.route('/send')
def send_message():
    text = request.args.get('text', '')
    if not text:
        return 'no text', 400
    
    # Wake word filter: only process if text starts with "Гермес" or "Hermes"
    match = re.match(r'^\s*(?:гермес|hermes)\b[,\s]*\s*(.*)$', text, re.IGNORECASE)
    
    if match:
        command = match.group(1).strip()
        url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
        resp = requests.post(url, json={
            "chat_id": MY_CHAT_ID,
            "text": f"🎤 {command}"
        })
        return f"ok: {resp.status_code}"
    else:
        # No wake word — silently ignore
        return "ignored: no wake word", 200

@app.route('/health')
def health():
    return 'ok'

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5555, debug=False)
```

### 3. Cloudflare Tunnel
```bash
# Start tunnel pointing to Flask proxy
terminal(background=true, command="cloudflared tunnel --url http://localhost:5555 2>/tmp/voice-tunnel.log")

# Get URL
sleep 10
grep -oP 'https?://[a-z-]+\.trycloudflare\.com' /tmp/voice-tunnel.log | tail -1
```

### 4. Telegram Bot (forwarder)
A simple aiogram bot that receives the forwarded message and sends it to the main Hermes chat. Created via @BotFather, used only as a relay.

## Wake Word Filtering

The Flask proxy checks if the text starts with "Гермес" (Russian) or "Hermes" (English), case-insensitive.

- **"Гермес, привет как дела"** → forwards `🎤 привет как дела`
- **"Гермес тест"** → forwards `🎤 тест`
- **"просто болтовня"** → **ignored** (no wake word)
- **"Hermes hello"** → forwards `🎤 hello`

## ⚠️ IMPORTANT: MacroDroid Limitations

MacroDroid has **severe limitations** that make it unsuitable as a permanent voice solution:

1. **No continuous background listening** — MacroDroid triggers fire ONCE on an event, then stop. It cannot keep the microphone open indefinitely waiting for a wake word.
2. **No wake-word filtering on device** — sends whatever it hears, no pre-filter for "Гермес". All filtering must happen server-side.
3. **Test button bypasses dictation** — "Тестировать макрос" sends literal `[DICT]` text, not the actual dictated result.
4. **Only one-shot commands** — press → dictate → send. No persistent listening session.

### Better solution: G Vox Flutter app

For continuous listening with wake word, use the custom Flutter companion app (`flutter-voice-companion` skill):
- Continuous mic while toggle is ON
- Wake-word "Гермес" filtering on device
- Two-state on/off toggle button
- Session timer + counter
- Expandable: camera, GPS, app control
- APK for Android, installable by any user

## Pitfalls (remaining from MacroDroid approach)

1. **Battery optimization** — Android may kill MacroDroid in background. Disable battery optimization for MacroDroid in system settings.

2. **Google Assistant interception** — if Google Assistant opens instead of triggering MacroDroid, the command phrase may not match. Ensure the trigger phrase exactly matches what you say.

3. **Cloudflare Tunnel ephemeral** — tunnel URLs die after ~hours. Keep the session alive or recreate on resume.

4. **Dictation variable in MacroDroid** — the text variable may not be visible as "Dictation result". In some versions, use the "Trigger that fired" variable which contains the spoken text.

5. **URL encoding** — spaces and special characters in dictation text are URL-encoded by MacroDroid. Flask's `request.args.get()` auto-decodes them.

## Verification

```bash
# Health check
curl -s http://localhost:5555/health

# Test with wake word
curl -s "http://localhost:5555/send?text=%D0%93%D0%B5%D1%80%D0%BC%D0%B5%D1%81%20%D0%BF%D1%80%D0%B8%D0%B2%D0%B5%D1%82"

# Test without wake word (should ignore)
curl -s "http://localhost:5555/send?text=just%20noise"

# Test through tunnel
curl -s "https://<tunnel>.trycloudflare.com/health"
```
