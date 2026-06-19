# Silero TTS — Setup & Usage Reference

## When to Use
- Piper voice quality is not sufficient
- Need a different Russian female voice (kseniya, baya, natasha, irina, aigul)
- Need male voices (aidar, ruslan, erdni)

## System-Specific Setup Notes
- **OS**: Debian/Ubuntu (no `apt` without sudo, no `pip` standalone)
- **Python venv**: create with `uv venv <name>` (python3.13 needs `python3-venv` for stdlib venv, not available without sudo; `uv venv` works without it)
- **Package manager**: `uv pip install <pkg>` (NOT `pip install` — pip binary is absent)
- **wget**: not available, use `curl -L -o` instead
- **HuggingFace torch.hub cache**: goes to `$HOME/.cache/torch/hub/`

## Installation

```bash
cd /opt/data

# Create venv via uv
uv venv silero-env

# Install dependencies
uv pip install torch torchaudio --index-url https://download.pytorch.org/whl/cpu
uv pip install scipy   # for WAV saving (avoids torchcodec dependency)
```

## Usage

```python
import torch, os, subprocess
import numpy as np
from scipy.io import wavfile

# Load model (downloads to ~/.cache/torch/hub/ on first run)
model, utils = torch.hub.load(
    'snakers4/silero-models', 'silero_tts',
    language='ru', speaker='kseniya_v2',
    trust_repo=True, force_reload=False
)

# Generate — speaker is baked into model, no speaker param!
text = "Ваш текст здесь"
audio_list = model.apply_tts(texts=text, sample_rate=16000)
audio = audio_list[0] if isinstance(audio_list, list) else audio

# Save WAV via scipy (torchaudio.save needs torchcodec which may be missing)
audio_np = audio.squeeze().numpy().astype(np.float32)
wavfile.write('/tmp/output.wav', 16000, (audio_np * 32767).astype(np.int16))

# Convert to OGG/Opus for Telegram
subprocess.run(['ffmpeg', '-y', '-i', '/tmp/output.wav',
                '-c:a', 'libopus', '-b:a', '32k', '/tmp/output.ogg'],
               capture_output=True)
```

## Available Russian Speakers (verified correct names)

| Speaker ID | Gender | Notes |
|---|---|---|
| `kseniya_v2` | Female | Clear, natural — recommended |
| `baya_v2` | Female | Good alternative |
| `irina_v2` | Female | Clear, slightly formal |
| `natasha_v2` | Female | Warm tone |
| `aigul_v2` | Female | Tatar accent possible |
| `aidar_v2` | Male | Deep voice |
| `ruslan_v2` | Male | Clear, standard |
| `erdni_v2` | Male | Kalmyk accent possible |

**DO NOT use**: `xenia`, `xeniay`, `xenia_16khz`, `xeniay_16khz` — not in current Silero model hub.

## Pitfalls

1. **`trust_repo=True` is MANDATORY** — torch.hub.load will hang/fail without it in non-interactive context
2. **`force_reload=False`** — always use to avoid re-downloading on every call
3. **`apply_tts` signature**: `(texts: str, sample_rate: int = 16000)` — NO `speaker` param (speaker is set at model load time)
4. **Return type**: returns a list of tensors even for single string input — index `[0]`
5. **torchaudio.save fails** without torchcodec — use `scipy.io.wavfile.write` instead
6. **HOME env var**: must be set correctly for torch.hub cache
7. **First load downloads ~50MB** model; subsequent loads use cache
8. **140+ symbol warning**: Silero prints a warning but still works for long text — split into chunks if quality degrades
9. **Scheduling sudo/system reminders via cron**: cronjob tool blocks prompts matching threat patterns like `sudoers_mod`. Use memory entries instead, and remind manually.

## Performance
- Model load: ~2-3 seconds (first time), <1s from cache
- Real-time factor: ~0.3-0.5 on CPU (5s audio in ~2s)
- Works without GPU

## Wrapper Script
Pre-built wrapper at `/opt/data/silero_tts.py`:
```bash
python3 /opt/data/silero_tts.py "Текст" /opt/data/audio_cache/output.ogg 0.85
# Args: text, output_path, speed (0.85 = slightly slower)
```
