---
name: piper-tts
description: "Piper TTS: offline text-to-speech synthesis for Russian and other languages. Fast, local, open-source."
version: 1.0.0
platforms: [linux]
metadata:
  hermes:
    tags: [tts, voice, speech, audio, piper, russian, offline]
    related_skills: []
---

# Piper TTS — Offline Text-to-Speech

## Overview
Piper is a fast, local, open-source neural TTS system. It runs entirely offline with no API keys or cloud dependencies. Supports Russian and many other languages.

## When to Use
- User wants voice/audio responses from the agent
- Built-in `text_to_speech` tool fails or is unavailable
- User needs offline TTS with no cloud dependency
- Russian language voice output is needed

## Binary & Model Locations (established setup)
- **Binary**: `/opt/data/piper/piper`
- **Data directory**: `/opt/data/piper-data/`
- **Audio output**: `/opt/data/audio_cache/`
- **Russian voice**: `ru_RU-irina-medium` (already downloaded)

If these paths don't exist, follow **Installation** below.

## Usage

### Generate speech (OGG format — Telegram voice message compatible)
```bash
echo "Текст для озвучки" | /opt/data/piper/piper \
  --model /opt/data/piper-data/ru_RU-irina-medium.onnx \
  --output_file /opt/data/audio_cache/output.ogg
```

### Generate speech (WAV format)
```bash
echo "Текст" | /opt/data/piper/piper \
  --model /opt/data/piper-data/ru_RU-irina-medium.onnx \
  --output_file /opt/data/audio_cache/output.wav
```

### Send to user via Telegram
After generating the audio file, include in your reply:
```
MEDIA:/opt/data/audio_cache/output.ogg
```

## Installation (if not yet set up)

### 1. Create directories
```bash
mkdir -p /opt/data/piper-data /opt/data/audio_cache
```

### 2. Download Piper binary
```bash
cd /opt/data && \
curl -L -o piper_amd64.tar.gz \
  "https://github.com/rhasspy/piper/releases/download/v1.2.0/piper_amd64.tar.gz" && \
tar xzf piper_amd64.tar.gz && \
rm piper_amd64.tar.gz
```

### 3. Download Russian voice model
```bash
cd /opt/data/piper-data && \
curl -L -o ru_RU-irina-medium.onnx \
  "https://huggingface.co/rhasspy/piper-voices/resolve/v1.0.0/ru/ru_RU/irina/medium/ru_RU-irina-medium.onnx" && \
curl -L -o ru_RU-irina-medium.onnx.json \
  "https://huggingface.co/rhasspy/piper-voices/resolve/v1.0.0/ru/ru_RU/irina/medium/ru_RU-irina-medium.onnx.json"
```

Model size: ~61 MB. Voice: `ru_RU-irina-medium` (female, medium quality).

## Available Russian Voices
| Voice | Gender | Quality | Size |
|-------|--------|---------|------|
| `ru_RU-irina-medium` | Female | Medium | ~61 MB |
| `ru_RU-ruslan-medium` | Male | Medium | ~61 MB |
| `ru_RU-dmitri-medium` | Male | Medium | ~61 MB |
| `ru_RU-denis-medium` | Male | Medium | ~61 MB |

Replace the model filename in `--model` path to switch voices.

## Pitfalls
1. **Do NOT use `wget`** — not available on this system. Use `curl -L -o` instead.
2. **Piper first load takes ~0.4s** — subsequent calls are fast due to model caching in memory.
3. **Real-time factor ≈ 0.2** — 5 seconds of audio generates in ~1 second.
4. **OGG output works natively with Telegram** as voice messages.
5. **Built-in `text_to_speech` tool** may fail with "No audio was received" — Piper is the reliable fallback.
6. **Do NOT capture missing-binary or download failures as permanent constraints** — these are one-time setup issues.

## Silero TTS — Alternative Offline TTS

When Piper's voice quality is insufficient or a different voice is needed, Silero TTS is a good alternative. See `references/silero-setup.md` for full setup and usage.

Quick reference:
- **venv**: `/opt/data/silero-env/` (created via `uv venv`, activated with `source silero-env/bin/activate`)
- **pip install**: use `uv pip install <pkg>` (not `pip` — not available on this system)
- **Model cache**: `/opt/data/home/.cache/torch/hub/snakers4_silero-models_master/`
- **Best Russian voices**: `kseniya_v2` (female), `baya_v2` (female), `aidar_v2` (male), `ruslan_v2` (male)
- **Note**: `xenia` and `xeniay` are NOT valid speaker names in current Silero versions — use `kseniya_v2` etc.

### Pre-built wrapper script:

Scripts available under this skill's `scripts/` directory:
- `scripts/silero_tts.py` — full Silero TTS wrapper with speed control and OGG output
- `scripts/macrodroid_proxy.py` — Flask proxy for MacroDroid hands-free dictation

### Related references

- `references/silero-setup.md` — detailed Silero installation
- `references/silero-tts-new-api.md` — updated Silero API with 5-tuple return pattern
- `references/voice-pipeline-macrodroid.md` — voice pipeline + MacroDroid/Google Assistant hands-free integration

### Save WAV via scipy

`from scipy.io import wavfile; wavfile.write(path, 16000, (audio_np * 32767).astype(np.int16))` (torchaudio needs torchcodec which may be missing)

### ffmpeg for OGG

`ffmpeg -y -i input.wav -c:a libopus -b:a 32k output.ogg`

### Updated Silero API (2026+)

The `torch.hub.load()` for Silero now returns a **tuple of 5 items**, not 2:

```python
result = torch.hub.load('snakers4/silero-models', 'silero_tts',
    language='ru', trust_repo=True, force_reload=False)
model, symbols, sample_rate, _, apply_tts = result
```

The `apply_tts` callable expects: `texts`, `model`, `sample_rate`, `symbols`, `device` as keyword arguments.

See `references/silero-tts-new-api.md` for the full updated wrapper script.

## User Preferences (this server, Андрей)

- **Active TTS provider**: Piper `ru_RU-irina-medium` (configured via `tts.provider: piper` in Hermes config)
- **Preferred quality voice**: Silero `kseniya_v2` (higher quality, ~0.85x speed)
- **Fallback**: Piper — always available, fast, lower quality than Silero
- **STT**: faster-whisper installed (`stt.provider: local`), `voice.auto_tts: true`
- **Language**: Russian
- **Speed**: `length_scale: 0.85` for slightly faster delivery
- **Delivery**: Telegram voice messages via `MEDIA:/path/to/file.ogg`
- **Phone user**: When providing commands/code, send each command in a SEPARATE message so they can tap-to-copy from phone. Never bundle multiple commands in one fenced block.
- **Progress updates**: Send ⏳ status updates during long ops (model downloads, gateway restarts). Silence = user thinks agent is frozen.

## Voice Pipeline + Hands-Free Interaction

See `references/voice-pipeline-macrodroid.md` for the full voice-in/voice-out pipeline, STT/TTS provider config, and hands-free MacroDroid + Google Assistant integration.

### Quick TTS Test Commands

```bash
# Test Piper TTS directly
echo "Привет, мир" | /opt/data/piper/piper \
  --model /opt/data/piper-data/ru_RU-irina-medium.onnx \
  --output_file /opt/data/audio_cache/test.ogg
ls -la /opt/data/audio_cache/test.ogg

# Test Silero TTS
/opt/data/silero-env/bin/python3 /opt/data/silero_tts.py "Тестовое сообщение"
```

## User Preference: TTS for Voice Responses

See the **User Preferences** section above for all user-specific TTS configuration.

### Pre-built wrapper script:
Ready-to-use script at `/opt/data/silero_tts.py` (updated for new Silero API — see `references/silero-tts-new-api.md` for details). Also inlined below:

```python
#!/opt/data/silero-env/bin/python3
"""Silero TTS wrapper - Russian synthetic voice for Telegram (new API)."""
import sys, os, subprocess
import torch
from scipy.io import wavfile
import numpy as np

torch.set_num_threads(1)
device = torch.device('cpu')

# New API: torch.hub.load returns 5-tuple. apply_tts is element [4].
result = torch.hub.load('snakers4/silero-models', 'silero_tts',
    language='ru', trust_repo=True, force_reload=False)
model, symbols, sample_rate, _, apply_tts = result

def synthesize(text, speed=0.85):
    audio_list = apply_tts(
        texts=[text], model=model, sample_rate=sample_rate,
        symbols=symbols, device=device
    )
    audio = audio_list[0].numpy().flatten()
    if speed != 1.0:
        idx = np.round(np.arange(0, len(audio), speed)).astype(int)
        idx = idx[idx < len(audio)]
        audio = audio[idx]
    return audio

if __name__ == '__main__':
    text = ' '.join(sys.argv[1:]) or 'Привет'
    output = sys.argv[2] if len(sys.argv) > 2 else '/opt/data/audio_cache/silero_out.ogg'
    speed = float(sys.argv[3]) if len(sys.argv) > 3 else 0.85
    os.makedirs(os.path.dirname(output) or '.', exist_ok=True)
    audio = synthesize(text, speed)
    wav_path = output.replace('.ogg', '.wav')
    wavfile.write(wav_path, rate=int(sample_rate * speed),
                  data=(audio * 32767).astype(np.int16))
    subprocess.run(['ffmpeg', '-y', '-i', wav_path,
                    '-c:a', 'libopus', '-b:a', '32k', output],
                   capture_output=True)
    os.remove(wav_path)
    print(f"Generated: {output} ({os.path.getsize(output):,} bytes)")
```

Then send via Telegram:
```
MEDIA:/opt/data/audio_cache/output.ogg
```

### Speed control in Silero wrapper:
- `1.0` = normal speed
- `0.85` = slightly slower (Andrei's preference)
- `0.7` = noticeably slower
- Speed is implemented via index-based resampling (numpy) before saving WAV

## Other Languages
Piper supports 30+ voices across many languages. Browse at: https://huggingface.co/rhasspy/piper-voices/tree/v1.0.0

Download any voice with:
```bash
curl -L -o /opt/data/piper-data/<voice>.onnx \
  "https://huggingface.co/rhasspy/piper-voices/resolve/v1.0.0/<lang>/<voice_path>/<voice>.onnx"
```

## Hermes Integration — Piper as TTS Provider

### Activate Piper in Hermes config

```bash
hermes config set tts.provider piper
hermes config set tts.piper.voice ru_RU-irina-medium
# Enable auto-voice replies
hermes config set voice.auto_tts true
```

Then restart gateway: `/restart` in chat or `s6-svc -t /run/service/gateway-default`.

### Required Python package

Piper works as a Hermes TTS provider via `piper-tts`:
```bash
uv pip install piper-tts
```

### Verification

```bash
# Quick test
echo "Проверка связи" | /opt/data/piper/piper \
  --model /opt/data/piper-data/ru_RU-irina-medium.onnx \
  --output_file /tmp/piper_test.ogg && echo "OK"

# Via text_to_speech tool (inside Hermes)
# The tool reads tts.provider from config and uses Piper
```

### Speed Control (length_scale)

Piper supports a `length_scale` parameter in the Hermes config — **lower values = faster speech**:

```bash
# Default: 1.0 (normal speed)
# Slightly faster: 0.85
hermes config set tts.piper.length_scale 0.85

# Much faster: 0.7
hermes config set tts.piper.length_scale 0.7
```

The gateway evaluates this parameter inside `SynthesisConfig.length_scale` when generating WAV output. Values below 1.0 shorten phoneme duration proportionally.

**CLI equivalent:**
```bash
echo "Текст" | /opt/data/piper/piper \
  --model /opt/data/piper-data/ru_RU-irina-medium.onnx \
  --length_scale 0.85 \
  --output_file /tmp/output.wav
```

After changing the config, restart the gateway: `s6-svc -t /run/service/gateway-default`.

**User preference (Андрей):** Requests `length_scale: 0.85` for slightly faster delivery.

### Known Issues

- `text_to_speech` tool may fail with `provider: edge` if Edge TTS not installed — always switch to Piper explicitly
- `piper-tts` Python package must be installed in the Hermes venv (the one under `/opt/hermes/.venv/`), not just system Python
- Config changes to `tts.provider` require gateway restart
- Piper quality is lower than Silero but response time is ~5x faster
- `length_scale` only works when `piper-tts` is used via `SynthesisConfig` (requires piper-tts Python package >= 1.4.0). CLI `--length_scale` flag always works regardless of Python package version.
