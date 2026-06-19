# Voice Pipeline + Hands-Free Interaction (MacroDroid)

## Full Voice-In / Voice-Out Pipeline

User sends a **voice message** → Hermes **transcribes it** (STT) → **processes** the text → **generates speech** (TTS) → delivers as **voice message**.

### STT (Speech-to-Text) Setup

```bash
# Install faster-whisper (already done in Hermes venv)
uv pip install faster-whisper

# Configure
hermes config set stt.enabled true
hermes config set stt.provider local
```

`stt.local.model: base` is the default — good balance of accuracy vs speed.
Available models: `tiny`, `base`, `small`, `medium`, `large-v3`.

### TTS Provider Setup

```bash
# Piper (currently active — works reliably)
hermes config set tts.provider piper
hermes config set tts.piper.voice ru_RU-irina-medium

# Auto-voice replies
hermes config set voice.auto_tts true
```

Or toggle at runtime in chat:
- `/voice on` — voice-in/voice-out mode
- `/voice tts` — always answer with voice
- `/voice off` — text only

### Verification

```bash
# Check config
head -5 /opt/data/config.yaml | grep stt
grep -A3 "voice:" /opt/data/config.yaml | head -5

# Test Piper TTS directly
echo "Привет, мир" | /opt/data/piper/piper \
  --model /opt/data/piper-data/ru_RU-irina-medium.onnx \
  --output_file /opt/data/audio_cache/test.ogg
ls -la /opt/data/audio_cache/test.ogg
```

### Pitfalls

- `text_to_speech` tool with `provider: edge` fails — Edge TTS module not installed
- Piper needs `piper-tts` Python package: `uv pip install piper-tts`
- STT config needs gateway restart to take effect (s6-svc -t /run/service/gateway-default)
- faster-whisper first run downloads a ~1GB model — send ⏳ status update before starting
- Silero first `torch.hub.load()` downloads a 136MB model — send status update first
- Gateway restart via `s6-svc -t` takes 2-5 seconds — don't test TTS immediately after

## Hands-Free Voice Interaction (MacroDroid + Google Assistant)

### Architecture

```
User says "Hey Google, Гермес"
    → Google Assistant (wake word, built-in)
    → MacroDroid (automation app, free)
        → Takes dictation (user speaks request)
        → Sends to proxy server or Telegram Bot API
    → Hermes Agent receives text
    → Hermes responds via TTS → Telegram voice message
    → User hears in earphones
```

### Prerequisites for Android

1. **Google Assistant** — must be active with "Hey Google" wake word
2. **MacroDroid** — install from Play Market (free, by ArloSoft)

### Option A: MacroDroid → Telegram Bot API (no proxy)

Configure MacroDroid HTTP request action:
- **Trigger:** Google Assistant → "Google Assistant command" → keyword: `Гермес`
- **Action:** HTTP request (GET)
- **URL:** `https://api.telegram.org/bot<TOKEN>/sendMessage?chat_id=<CHAT_ID>&text=<DICTATED>`

### Option B: MacroDroid → HTTP proxy server

When MacroDroid can't inject the dictation result variable, set up a Flask proxy:

```python
from flask import Flask, request
import requests

app = Flask(__name__)
BOT_TOKEN = "8887..."
MY_CHAT_ID = 399924132

@app.route('/send')
def send_message():
    text = request.args.get('text', '')
    if not text:
        return 'no text', 400
    resp = requests.post(
        f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage",
        json={"chat_id": MY_CHAT_ID, "text": f"🎤 {text}"}
    )
    return f"ok: {resp.status_code}"

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5555)
```

Run with: `uv run python3 proxy_server.py`

### Known Limitations

- **No custom wake word** — Android does not allow replacing "Hey Google"
- **Dictation variable** in MacroDroid varies by version — search for `dictat`, `голос`, `диктов`
- **No continuous conversation** — each "Hey Google, Гермес" starts a new macro session
